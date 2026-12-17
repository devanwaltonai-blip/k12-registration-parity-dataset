import Foundation
import PDFKit
import CoreGraphics

func pdfString(_ dict: CGPDFDictionaryRef, _ key: String) -> String {
    var strRef: CGPDFStringRef?
    if CGPDFDictionaryGetString(dict, key, &strRef), let s = strRef {
        if let cf = CGPDFStringCopyTextString(s) {
            return (cf as String).replacingOccurrences(of: "\n", with: " ").replacingOccurrences(of: "\r", with: " ").trimmingCharacters(in: .whitespacesAndNewlines)
        }
    }
    return ""
}

func csvEscape(_ s: String) -> String {
    if s.contains(",") || s.contains("\"") || s.contains("\n") || s.contains("\r") {
        return "\"" + s.replacingOccurrences(of: "\"", with: "\"\"") + "\""
    }
    return s
}

func inspectPDF(path: String) -> [String] {
    let url = URL(fileURLWithPath: path)
    let fileName = url.lastPathComponent
    let fileSize = (try? FileManager.default.attributesOfItem(atPath: path)[.size] as? Int) ?? -1
    guard let cgDoc = CGPDFDocument(url as CFURL) else {
        return [fileName, String(fileSize), "0", "0", "0", "0", "", "0", "0", "0", "0", "0", "0", "", "", "", "", "open_failed"]
    }
    let pageCount = cgDoc.numberOfPages
    let isEncrypted = cgDoc.isEncrypted ? "1" : "0"
    let allowsCopy = cgDoc.allowsCopying ? "1" : "0"

    var hasStructTree = "0"
    var isMarked = "0"
    var langTag = ""
    var hasAcroForm = "0"
    var acroFieldsCount = 0
    var displayDocTitle = "0"

    if let catalog = cgDoc.catalog {
        var obj: CGPDFObjectRef?
        if CGPDFDictionaryGetObject(catalog, "StructTreeRoot", &obj) {
            hasStructTree = "1"
        }
        var markDict: CGPDFDictionaryRef?
        if CGPDFDictionaryGetDictionary(catalog, "MarkInfo", &markDict), let md = markDict {
            var markedVal: CGPDFBoolean = 0
            if CGPDFDictionaryGetBoolean(md, "Marked", &markedVal), markedVal != 0 {
                isMarked = "1"
            }
        }
        langTag = pdfString(catalog, "Lang")
        var acroDict: CGPDFDictionaryRef?
        if CGPDFDictionaryGetDictionary(catalog, "AcroForm", &acroDict), let ad = acroDict {
            hasAcroForm = "1"
            var fieldsArr: CGPDFArrayRef?
            if CGPDFDictionaryGetArray(ad, "Fields", &fieldsArr), let fa = fieldsArr {
                acroFieldsCount = CGPDFArrayGetCount(fa)
            }
        }
        var vpDict: CGPDFDictionaryRef?
        if CGPDFDictionaryGetDictionary(catalog, "ViewerPreferences", &vpDict), let vp = vpDict {
            var dtVal: CGPDFBoolean = 0
            if CGPDFDictionaryGetBoolean(vp, "DisplayDocTitle", &dtVal), dtVal != 0 {
                displayDocTitle = "1"
            }
        }
    }

    var title = ""
    var creationDate = ""
    var modDate = ""
    var creator = ""
    var producer = ""
    if let info = cgDoc.info {
        title = pdfString(info, "Title")
        creationDate = pdfString(info, "CreationDate")
        modDate = pdfString(info, "ModDate")
        creator = pdfString(info, "Creator")
        producer = pdfString(info, "Producer")
    }
    let hasTitle = title.isEmpty ? "0" : "1"

    // Count actual interactive widget annotations across pages using PDFKit
    var widgetCount = 0
    var pagesWithWidgets = 0
    if let pdfDoc = PDFDocument(url: url) {
        for i in 0..<pdfDoc.pageCount {
            if let page = pdfDoc.page(at: i) {
                var pageWidgets = 0
                for ann in page.annotations {
                    if ann.type == "Widget" || !(ann.fieldName ?? "").isEmpty {
                        pageWidgets += 1
                    }
                }
                if pageWidgets > 0 {
                    widgetCount += pageWidgets
                    pagesWithWidgets += 1
                }
            }
        }
    }

    return [
        fileName, String(fileSize), String(pageCount), isEncrypted, allowsCopy,
        hasStructTree, isMarked, langTag, hasTitle, displayDocTitle,
        hasAcroForm, String(acroFieldsCount), String(widgetCount), String(pagesWithWidgets),
        creationDate, modDate, creator, producer, "ok"
    ]
}

let args = CommandLine.arguments
if args.count < 3 {
    fputs("Usage: inspect_pdfs <file_list.txt> <output.csv>\n", stderr)
    exit(1)
}
let listPath = args[1]
let outPath = args[2]
guard let content = try? String(contentsOfFile: listPath, encoding: .utf8) else {
    fputs("Cannot read list file\n", stderr)
    exit(1)
}
let paths = content.components(separatedBy: .newlines).filter { !$0.trimmingCharacters(in: .whitespaces).isEmpty }

var lines: [String] = []
lines.append("file_name,file_size,page_count,is_encrypted,allows_copy,has_struct_tree,is_marked,lang_tag,has_title,display_doc_title,has_acroform,acro_fields_count,widget_count,pages_with_widgets,creation_date,mod_date,creator,producer,status")

for (idx, p) in paths.enumerated() {
    autoreleasepool {
        let row = inspectPDF(path: p)
        lines.append(row.map(csvEscape).joined(separator: ","))
    }
    if (idx + 1) % 250 == 0 {
        fputs("Processed \(idx + 1)/\(paths.count)\n", stderr)
    }
}

try lines.joined(separator: "\n").write(toFile: outPath, atomically: true, encoding: .utf8)
fputs("Done: \(paths.count) PDFs written to \(outPath)\n", stderr)
