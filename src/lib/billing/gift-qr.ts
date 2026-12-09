import qrcode from "qrcode-generator";
import { qrRuns } from "@bucket-foundation/academy-shared/src/lib/billing/gift-card";

export function qrModules(text: string): boolean[][] {
  const qr = qrcode(0, "M");
  qr.addData(text);
  qr.make();
  const n = qr.getModuleCount();
  return Array.from({ length: n }, (_, r) => Array.from({ length: n }, (_, c) => qr.isDark(r, c)));
}

export function qrTableHtml(text: string, cell = 4, ink = "#231F20", paper = "#FFFFFF"): string {
  const rows = qrModules(text);
  const quiet = 4 * cell;
  const width = rows.length * cell;
  const line = (row: boolean[]) => `<tr><td style="padding:0;line-height:0;font-size:0"><table role="presentation" cellpadding="0" cellspacing="0" border="0" width="${width}" style="border-collapse:collapse"><tr>${qrRuns(row).map((r) => `<td width="${r.span * cell}" height="${cell}" bgcolor="${r.dark ? ink : paper}" style="padding:0;line-height:0;font-size:0"></td>`).join("")}</tr></table></td></tr>`;
  return `<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="${width + quiet * 2}" bgcolor="${paper}" style="border-collapse:collapse"><tr><td style="padding:${quiet}px"><table role="presentation" cellpadding="0" cellspacing="0" border="0" width="${width}" style="border-collapse:collapse">${rows.map(line).join("")}</table></td></tr></table>`;
}
