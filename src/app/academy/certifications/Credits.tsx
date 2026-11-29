import lc from "@/components/academy/light.module.css";

export interface LicenceRow {
  licence: string;
  licenceUrl?: string;
  publishers: string[];
}

const CC_URL: Record<string, string> = {
  "CC-BY": "https://creativecommons.org/licenses/by/4.0/",
  "CC-BY-SA": "https://creativecommons.org/licenses/by-sa/4.0/",
  "CC-BY-NC-SA": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
  "CC0": "https://creativecommons.org/publicdomain/zero/1.0/",
};

export function shareAlike(licence: string): boolean {
  return /(^|-)SA(-|$)/.test(licence.toUpperCase());
}

export default function Credits({ polingual, licences = [], body }: { polingual: boolean; licences?: LicenceRow[]; body?: string }) {
  return (
    <footer className="mt-10 border-t border-[color:var(--hairline)] pt-4 text-[12px] leading-[1.7] text-[color:var(--basalt-3)]">
      <p>
        Bucket is not affiliated with {body ?? "any exam body"} and has no endorsement from {body ? "it" : "them"}. Exam names appear only
        to identify the exam.
      </p>
      <p>
        Sources: <a className={lc.a} href="https://www.onetcenter.org/database.html">O*NET</a> under{" "}
        <a className={lc.a} href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>,{" "}
        <a className={lc.a} href="https://esco.ec.europa.eu/">ESCO</a>,{" "}
        <a className={lc.a} href="https://nces.ed.gov/ipeds/cipcode/">CIP and IPEDS</a>,{" "}
        <a className={lc.a} href="https://uis.unesco.org/en/topic/international-standard-classification-education-isced">ISCED</a>.
        {polingual && (
          <>
            {" "}Language data: <a className={lc.a} href="https://www.wiktionary.org/">Wiktionary</a> via{" "}
            <a className={lc.a} href="https://kaikki.org/">Kaikki</a>, under{" "}
            <a className={lc.a} href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA</a>. Bucket derives word lists and links from these entries; the derived data is shared under the same CC BY-SA licence.
          </>
        )}
      </p>
      {licences.length > 0 && (
        <p>
          Open study sections, linked as published and not modified by Bucket:{" "}
          {licences.map((l, k) => (
            <span key={l.licence}>
              {k > 0 && "; "}
              {Array.from(new Set(l.publishers)).join(", ") || "publisher not listed"} under{" "}
              {l.licenceUrl ?? CC_URL[l.licence] ? (
                <a className={lc.a} href={l.licenceUrl ?? CC_URL[l.licence]}>
                  {l.licence}
                </a>
              ) : (
                l.licence
              )}
              {shareAlike(l.licence) && ", share-alike: reuse of these sections keeps the same licence"}
            </span>
          ))}
          .
        </p>
      )}
    </footer>
  );
}
