/// <reference types="next/image-types/global" />
const extensions = (require as unknown as { extensions: Record<string, (m: { exports: unknown }) => void> }).extensions;
extensions[".css"] = (m) => {
  m.exports = new Proxy({}, { get: (_t, key) => (key === "__esModule" ? false : String(key)) });
};
