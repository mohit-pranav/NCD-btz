import { Navbar } from "@/components/ui/mini-navbar";
import { Footerdemo } from "@/components/ui/footer-section";

export default function PrivacyPage() {
    return (
        <main className="min-h-screen bg-[#030014] text-white">
            <Navbar />

            <div className="container mx-auto px-6 pt-32 pb-20 max-w-4xl">
                <h1 className="text-4xl md:text-5xl font-bold mb-8">Privacy Policy</h1>
                <p className="text-gray-400 mb-12">Last updated: January 14, 2026</p>

                <div className="prose prose-invert prose-lg max-w-none space-y-8">
                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">1. Introduction</h2>
                        <p className="text-gray-300 leading-relaxed">
                            Welcome to NCD INAI. We respect your privacy and are committed to protecting your personal data.
                            This privacy policy will inform you about how we look after your personal data when you visit our
                            website and tell you about your privacy rights and how the law protects you.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">2. Data We Collect</h2>
                        <p className="text-gray-300 leading-relaxed mb-4">
                            We may collect, use, store and transfer different kinds of personal data about you:
                        </p>
                        <ul className="list-disc list-inside text-gray-300 space-y-2 ml-4">
                            <li>Identity Data: first name, last name, username</li>
                            <li>Contact Data: email address</li>
                            <li>Technical Data: IP address, browser type, time zone</li>
                            <li>Usage Data: how you use our website and services</li>
                            <li>Content Data: websites and content you generate using our AI</li>
                        </ul>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">3. How We Use Your Data</h2>
                        <p className="text-gray-300 leading-relaxed">
                            We use your data to provide and improve our AI website generation services,
                            communicate with you about updates, provide customer support, and ensure the
                            security of our platform.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">4. Data Security</h2>
                        <p className="text-gray-300 leading-relaxed">
                            We have implemented appropriate security measures to prevent your personal data
                            from being accidentally lost, used, altered, disclosed, or accessed in an unauthorized way.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">5. Your Rights</h2>
                        <p className="text-gray-300 leading-relaxed">
                            You have the right to access, correct, delete, or export your personal data at any time.
                            Contact us at privacy@ncdinai.com to exercise these rights.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">6. Contact Us</h2>
                        <p className="text-gray-300 leading-relaxed">
                            For any questions about this privacy policy, please contact us at:
                            <br />
                            <a href="mailto:privacy@ncdinai.com" className="text-blue-400 hover:text-blue-300">
                                privacy@ncdinai.com
                            </a>
                        </p>
                    </section>
                </div>
            </div>

            <Footerdemo />
        </main>
    );
}
