import { Navbar } from "@/components/ui/mini-navbar";
import { Footerdemo } from "@/components/ui/footer-section";

export default function TermsPage() {
    return (
        <main className="min-h-screen bg-[#030014] text-white">
            <Navbar />

            <div className="container mx-auto px-6 pt-32 pb-20 max-w-4xl">
                <h1 className="text-4xl md:text-5xl font-bold mb-8">Terms of Service</h1>
                <p className="text-gray-400 mb-12">Last updated: January 14, 2026</p>

                <div className="prose prose-invert prose-lg max-w-none space-y-8">
                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">1. Acceptance of Terms</h2>
                        <p className="text-gray-300 leading-relaxed">
                            By accessing and using NCD INAI, you accept and agree to be bound by the terms and
                            conditions of this agreement. If you do not agree to these terms, please do not use our service.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">2. Description of Service</h2>
                        <p className="text-gray-300 leading-relaxed">
                            NCD INAI provides an AI-powered website generation platform that allows users to create
                            websites through natural language descriptions. Our service includes website generation,
                            editing, and hosting capabilities.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">3. User Accounts</h2>
                        <p className="text-gray-300 leading-relaxed">
                            You are responsible for maintaining the confidentiality of your account credentials
                            and for all activities that occur under your account. You must immediately notify us
                            of any unauthorized use of your account.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">4. Intellectual Property</h2>
                        <p className="text-gray-300 leading-relaxed">
                            You retain ownership of the content you create using our platform. However, you grant
                            us a license to use, store, and process your content to provide our services. Our
                            platform, including its design, features, and technology, remains our property.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">5. Acceptable Use</h2>
                        <p className="text-gray-300 leading-relaxed mb-4">
                            You agree not to use our service to:
                        </p>
                        <ul className="list-disc list-inside text-gray-300 space-y-2 ml-4">
                            <li>Create illegal, harmful, or offensive content</li>
                            <li>Infringe on intellectual property rights</li>
                            <li>Distribute malware or spam</li>
                            <li>Attempt to hack or disrupt our service</li>
                            <li>Violate any applicable laws or regulations</li>
                        </ul>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">6. Limitation of Liability</h2>
                        <p className="text-gray-300 leading-relaxed">
                            NCD INAI shall not be liable for any indirect, incidental, special, consequential,
                            or punitive damages resulting from your use of or inability to use the service.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">7. Changes to Terms</h2>
                        <p className="text-gray-300 leading-relaxed">
                            We reserve the right to modify these terms at any time. We will notify users of
                            significant changes via email or through our platform.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">8. Contact</h2>
                        <p className="text-gray-300 leading-relaxed">
                            For questions about these terms, contact us at:
                            <br />
                            <a href="mailto:legal@ncdinai.com" className="text-blue-400 hover:text-blue-300">
                                legal@ncdinai.com
                            </a>
                        </p>
                    </section>
                </div>
            </div>

            <Footerdemo />
        </main>
    );
}
