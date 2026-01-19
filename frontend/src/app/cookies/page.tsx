import { Navbar } from "@/components/ui/mini-navbar";
import { Footerdemo } from "@/components/ui/footer-section";

export default function CookiesPage() {
    return (
        <main className="min-h-screen bg-[#030014] text-white">
            <Navbar />

            <div className="container mx-auto px-6 pt-32 pb-20 max-w-4xl">
                <h1 className="text-4xl md:text-5xl font-bold mb-8">Cookie Policy</h1>
                <p className="text-gray-400 mb-12">Last updated: January 14, 2026</p>

                <div className="prose prose-invert prose-lg max-w-none space-y-8">
                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">1. What Are Cookies</h2>
                        <p className="text-gray-300 leading-relaxed">
                            Cookies are small text files that are placed on your computer or mobile device when
                            you visit a website. They are widely used to make websites work more efficiently and
                            provide information to the website owners.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">2. How We Use Cookies</h2>
                        <p className="text-gray-300 leading-relaxed mb-4">
                            We use cookies for the following purposes:
                        </p>
                        <ul className="list-disc list-inside text-gray-300 space-y-2 ml-4">
                            <li><strong>Essential Cookies:</strong> Required for the website to function properly</li>
                            <li><strong>Authentication Cookies:</strong> Remember your login status</li>
                            <li><strong>Analytics Cookies:</strong> Help us understand how visitors use our site</li>
                            <li><strong>Preference Cookies:</strong> Remember your settings and preferences</li>
                        </ul>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">3. Types of Cookies We Use</h2>
                        <div className="space-y-4">
                            <div className="p-4 bg-white/5 rounded-xl border border-white/10">
                                <h3 className="font-semibold text-white mb-2">Session Cookies</h3>
                                <p className="text-gray-400 text-sm">
                                    Temporary cookies that expire when you close your browser. Used for essential
                                    functionality like maintaining your session.
                                </p>
                            </div>
                            <div className="p-4 bg-white/5 rounded-xl border border-white/10">
                                <h3 className="font-semibold text-white mb-2">Persistent Cookies</h3>
                                <p className="text-gray-400 text-sm">
                                    Cookies that remain on your device for a set period. Used for remembering
                                    your preferences and login information.
                                </p>
                            </div>
                            <div className="p-4 bg-white/5 rounded-xl border border-white/10">
                                <h3 className="font-semibold text-white mb-2">Third-Party Cookies</h3>
                                <p className="text-gray-400 text-sm">
                                    Cookies set by third-party services like Clerk (authentication) and analytics providers.
                                </p>
                            </div>
                        </div>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">4. Managing Cookies</h2>
                        <p className="text-gray-300 leading-relaxed">
                            Most web browsers allow you to control cookies through their settings. You can usually
                            find these settings in the "Options" or "Preferences" menu of your browser. Note that
                            disabling cookies may affect the functionality of our website.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">5. Updates to This Policy</h2>
                        <p className="text-gray-300 leading-relaxed">
                            We may update this Cookie Policy from time to time. We will notify you of any changes
                            by posting the new policy on this page and updating the "Last updated" date.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4 text-white">6. Contact Us</h2>
                        <p className="text-gray-300 leading-relaxed">
                            If you have questions about our use of cookies, please contact us at:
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
