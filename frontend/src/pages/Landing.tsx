import { Developers } from "../components/landing/Developers";
import { Faq } from "../components/landing/Faq";
import { Footer } from "../components/landing/Footer";
import { Hero } from "../components/landing/Hero";
import { HowItWorks } from "../components/landing/HowItWorks";
import { LiveDemo } from "../components/landing/LiveDemo";
import { Nav } from "../components/landing/Nav";
import { Pricing } from "../components/landing/Pricing";

export default function Landing() {
  return (
    <>
      <Nav />
      <main>
        <Hero />
        <HowItWorks />
        <LiveDemo />
        <Developers />
        <Pricing />
        <Faq />
      </main>
      <Footer />
    </>
  );
}