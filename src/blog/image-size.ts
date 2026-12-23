// The pixel size of an image in public/, so a Markdown image can reserve its
// space before it loads. Posts are rendered at build time. Reads GIF and JPEG,
// the formats posts use; anything else gets no size.

import fs from "node:fs";
import path from "node:path";
import { site } from "@/content";

export function imageSize(src: string) {
  const local = src.startsWith(site.url) ? src.slice(site.url.length) : src;
  if (!local.startsWith("/")) return;
  const file = fs.readFileSync(path.join(process.cwd(), "public", local));
  if (file.toString("latin1", 0, 3) === "GIF") return { width: file.readUInt16LE(6), height: file.readUInt16LE(8) };
  if (file.readUInt16BE(0) !== 0xffd8) return;
  // Walk the JPEG's segments to the start-of-frame one, which holds the size.
  for (let at = 2; at + 9 < file.length; at += 2 + file.readUInt16BE(at + 2)) {
    const marker = file[at + 1];
    if (marker >= 0xc0 && marker <= 0xc3) return { width: file.readUInt16BE(at + 7), height: file.readUInt16BE(at + 5) };
  }
}
