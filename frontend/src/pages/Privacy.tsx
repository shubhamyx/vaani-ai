import { LegalLayout, LegalSection } from "../components/landing/LegalLayout";
import { SITE } from "../lib/site";

export default function Privacy() {
  return (
    <LegalLayout title="Privacy policy">
      <p>
        This policy explains what {SITE.name} collects when your company uses our website and API,
        and what we do with it. It follows India's Digital Personal Data Protection Act, 2023.
      </p>

      <LegalSection heading="What we collect">
        <ul className="list-disc space-y-1 pl-5">
          <li><b>Account details:</b> company name, work email, and a one-way hash of your password. We never store the password itself.</li>
          <li><b>API keys:</b> a one-way hash and a short prefix for display. The full key is shown to you once and never stored.</li>
          <li><b>Usage records:</b> for each translated turn, its duration, character counts and time, so we can show usage and bill accurately.</li>
        </ul>
      </LegalSection>

      <LegalSection heading="Call audio and translations">
        <p>
          Audio from calls is processed in memory to produce the translation. {SITE.name} does not save call audio,
          transcripts or translated text. To transcribe, translate and speak, the audio and text are sent to our
          speech provider, Sarvam AI, for processing.
        </p>
        <p>
          You are responsible for telling the people on your calls that an automated translation service is used.
        </p>
      </LegalSection>

      <LegalSection heading="Cookies and browser storage">
        <p>
          We use no tracking or advertising cookies. The dashboard keeps your login token in your browser's local
          storage so you stay signed in; logging out removes it.
        </p>
      </LegalSection>

      <LegalSection heading="How long we keep data">
        <p>
          Account details and usage records are kept while your account is active, and deleted when you ask us to
          close it, except where the law requires us to keep billing records.
        </p>
      </LegalSection>

      <LegalSection heading="Your rights">
        <p>
          You can ask to see, correct or delete your personal data, or withdraw consent, by writing to{" "}
          <a href={`mailto:${SITE.contactEmail}`} className="underline underline-offset-4">{SITE.contactEmail}</a>.
        </p>
      </LegalSection>
    </LegalLayout>
  );
}