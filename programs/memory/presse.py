"""Garde puis remet le presse-papiers entier (tous les types). Tout reste en mémoire vive, rien n'est écrit ni affiché."""
import subprocess
JS = """ObjC.import('AppKit');ObjC.import('Foundation');
function run(a){const p=$.NSPasteboard.generalPasteboard;
if(a[0]=='lire'){const o=[];const it=p.pasteboardItems;for(let i=0;i<it.count;i++){const x=it.objectAtIndex(i),d={};for(let j=0;j<x.types.count;j++){const t=x.types.objectAtIndex(j);const b=x.dataForType(t);if(b&&!b.isNil())d[t.js]=b.base64EncodedStringWithOptions(0).js}o.push(d)}return JSON.stringify(o)}
const s=$.NSString.alloc.initWithDataEncoding($.NSFileHandle.fileHandleWithStandardInput.readDataToEndOfFile,4).js;const l=JSON.parse(s);p.clearContents;const n=[];for(const d of l){const x=$.NSPasteboardItem.alloc.init;for(const t in d)x.setDataForType($.NSData.alloc.initWithBase64EncodedStringOptions(d[t],0),t);n.push(x)}if(n.length)p.writeObjects($(n));return 'ok'}"""


def garder():
    return subprocess.run(["osascript", "-l", "JavaScript", "-e", JS, "lire"], capture_output=True, text=True, check=True).stdout.strip()


def remettre(contenu):
    subprocess.run(["osascript", "-l", "JavaScript", "-e", JS, "ecrire"], input=contenu, capture_output=True, text=True, check=True)
    return garder() == contenu
