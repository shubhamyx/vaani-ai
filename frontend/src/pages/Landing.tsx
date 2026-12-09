import { Footer } from "../components/landing/Footer";
import { Hero } from "../components/landing/Hero";
import { HowItWorks } from "../components/landing/HowItWorks";
import { Nav } from "../components/landing/Nav";

export default function Landing() {
  return (
    <>
      <Nav />
      <main>
        <Hero />
        <HowItWorks />
        {/* 2.2: <LiveDemo />   2.3: <Developers /> <Pricing /> <Faq /> */}
      </main>
      <Footer />
    </>
  );
}