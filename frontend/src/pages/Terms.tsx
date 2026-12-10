import { LegalLayout, LegalSection } from "../components/landing/LegalLayout";
import { SITE } from "../lib/site";

export default function Terms() {
  return (
    <LegalLayout title="Terms of service">
      <p>By creating an account or using the {SITE.name} API, your company agrees to these terms.</p>

      <LegalSection heading="The service">
        <p>
          {SITE.name} provides real-time voice translation between supported Indian languages through an API.
          New accounts get a 7-day free trial. Paid plans and their limits are listed on our pricing page.
        </p>
      </LegalSection>

      <LegalSection heading="Machine translation can be wrong">
        <p>
          Translations are produced automatically and may contain errors. Do not rely on {SITE.name} alone where a
          mistake could cause harm, such as medical, legal or emergency situations.
        </p>
      </LegalSection>

      <LegalSection heading="Your responsibilities">
        <ul className="list-disc space-y-1 pl-5">
          <li>Keep your API keys secret. Activity using your keys counts as your activity.</li>
          <li>Tell call participants that an automated translation service is used, and get any consent the law requires.</li>
          <li>Do not use the service for anything unlawful, abusive or deceptive.</li>
        </ul>
      </LegalSection>

      <LegalSection heading="Suspension and termination">
        <p>
          You can close your account at any time. We may suspend accounts that break these terms or put the service
          or other customers at risk.
        </p>
      </LegalSection>

      <LegalSection heading="Liability">
        <p>
          The service is provided as is. To the extent the law allows, our total liability is limited to the amount
          you paid us in the three months before the claim.
        </p>
      </LegalSection>

      <LegalSection heading="Law and contact">
        <p>
          These terms are governed by the laws of India. Questions:{" "}
          <a href={`mailto:${SITE.contactEmail}`} className="underline underline-offset-4">{SITE.contactEmail}</a>.
        </p>
      </LegalSection>
    </LegalLayout>
  );
}