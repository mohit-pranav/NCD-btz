'use client';

import { ChevronLeft, ChevronRight, Check, ChevronDown, ExternalLink, RefreshCw, Trash2 } from 'lucide-react';

import { useState, useEffect, useRef } from 'react';
import { useParams } from 'next/navigation';
import dynamicImport from 'next/dynamic';
import styles from './page.module.css';
import * as api from '@/lib/api';
import { config } from '@/lib/config';
import ThemePanel from '@/components/features/ThemePanel';
import AssetManager from '@/components/features/AssetManager';
import PageManager from '@/components/features/PageManager';
import MonacoCodeViewer from '@/components/features/MonacoCodeViewer';
import MarkdownPreview from '@/components/features/MarkdownPreview';
import ThemeSelector, { ThemeOption } from '@/components/features/ThemeSelector';
import GoogleFontSelector from '@/components/features/GoogleFontSelector';
import { SignInButton, SignUpButton, SignedIn, SignedOut, UserButton } from '@clerk/nextjs';
import { AIInputWithFile } from '@/components/ui/ai-input-with-file';
import { ShiningText } from '@/components/ui/shining-text';

// Force dynamic rendering (no static generation during build)
export const dynamic = 'force-dynamic';

type BuilderStep = 'intent' | 'questions' | 'blueprint' | 'preview';

export default function BuilderPage() {
    const params = useParams();
    const sessionId = params.sessionId as string;

    const [step, setStep] = useState<BuilderStep>('intent');
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [isDropdownOpen, setIsDropdownOpen] = useState(false);



    // Session data
    const [session, setSession] = useState<api.Session | null>(null);
    const [questions, setQuestions] = useState<api.Question[]>([]);
    const [answers, setAnswers] = useState<Record<string, unknown>>({});
    const [intentText, setIntentText] = useState('');
    const [blueprint, setBlueprint] = useState<api.Blueprint | null>(null);
    const [blueprintMarkdown, setBlueprintMarkdown] = useState<string>('');
    const [previewUrl, setPreviewUrl] = useState('');
    const [generating, setGenerating] = useState(false);
    const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);

    // Theme and font state
    const [themes, setThemes] = useState<api.ThemeOption[]>([]);
    const [selectedTheme, setSelectedTheme] = useState<api.ThemeOption | null>(null);
    const [fonts, setFonts] = useState<api.FontInfo[]>([]);
    const [selectedFont, setSelectedFont] = useState<string>('Inter');
    const [loadingThemes, setLoadingThemes] = useState(false);

    // Custom input for multiselect
    const [customInput, setCustomInput] = useState('');

    // Reset dropdown and custom input when changing questions
    useEffect(() => {
        setIsDropdownOpen(false);
        setCustomInput('');
    }, [currentQuestionIndex]);

    const [chatMessage, setChatMessage] = useState('');
    const [chatHistory, setChatHistory] = useState<Array<{ role: 'user' | 'ai'; content: string }>>([]);
    const [isTyping, setIsTyping] = useState(false);

    // Iframe ref for forcing reload
    const iframeRef = useRef<HTMLIFrameElement>(null);

    // Load chat history on mount
    useEffect(() => {
        if (sessionId) {
            api.getChatHistory(sessionId)
                .then(history => {
                    if (history && history.length > 0) {
                        setChatHistory(history.map(msg => ({
                            role: msg.role,
                            content: msg.content
                        })));
                    }
                })
                .catch(err => console.error('Failed to load chat history:', err));
        }
    }, [sessionId]);

    const handleClearChat = async () => {
        if (!confirm('Are you sure you want to clear the chat history? This cannot be undone.')) return;

        try {
            await api.clearChatHistory(sessionId);
            setChatHistory([]);
        } catch (err) {
            console.error('Failed to clear chat:', err);
            alert('Failed to clear chat history');
        }
    };

    // Publish modal state
    const [showPublishModal, setShowPublishModal] = useState(false);
    const [isPublishing, setIsPublishing] = useState(false);

    // Resizable panels
    const [previewWidth, setPreviewWidth] = useState(65); // percentage
    const [isResizing, setIsResizing] = useState(false);

    // Handle panel resize
    const handleMouseDown = () => {
        setIsResizing(true);
    };

    const handleMouseMove = (e: MouseEvent) => {
        if (!isResizing) return;

        const container = document.querySelector(`.${styles.previewContainer}`);
        if (!container) return;

        const containerRect = container.getBoundingClientRect();
        const newWidth = ((e.clientX - containerRect.left) / containerRect.width) * 100;

        // Constrain between 30% and 80%
        if (newWidth >= 30 && newWidth <= 80) {
            setPreviewWidth(newWidth);
        }
    };

    const handleMouseUp = () => {
        setIsResizing(false);
    };

    useEffect(() => {
        if (isResizing) {
            document.addEventListener('mousemove', handleMouseMove);
            document.addEventListener('mouseup', handleMouseUp);
            document.body.style.cursor = 'ew-resize';
            document.body.style.userSelect = 'none';
        } else {
            document.removeEventListener('mousemove', handleMouseMove);
            document.removeEventListener('mouseup', handleMouseUp);
            document.body.style.cursor = '';
            document.body.style.userSelect = '';
        }

        return () => {
            document.removeEventListener('mousemove', handleMouseMove);
            document.removeEventListener('mouseup', handleMouseUp);
            document.body.style.cursor = '';
            document.body.style.userSelect = '';
        };
    }, [isResizing]);
    const [deviceMode, setDeviceMode] = useState<'desktop' | 'mobile'>('desktop');
    const [viewMode, setViewMode] = useState<'preview' | 'code'>('preview');

    // Load session and questions
    useEffect(() => {
        async function loadSession() {
            try {
                const sessionData = await api.getSessionStatus(sessionId);
                setSession(sessionData);

                // Determine current step based on session status
                if (sessionData.files_generated.length > 0) {
                    // For already generated projects, show preview immediately without loading
                    setStep('preview');
                    setLoading(false);  // Stop loading instantly

                    if (sessionData.preview_url) {
                        // ⚡ FAST PATH: Use the URL from session data directly
                        // Add cache-busting timestamp to always get latest version
                        const timestamp = new Date().getTime();
                        const cacheBustedUrl = sessionData.preview_url.includes('?')
                            ? `${sessionData.preview_url}&t=${timestamp}`
                            : `${sessionData.preview_url}?t=${timestamp}`;
                        console.log('⚡ Using preview URL with cache-buster:', cacheBustedUrl);
                        setPreviewUrl(cacheBustedUrl);
                    } else {
                        // 🐢 SLOW PATH: Fallback to fetching it (for backward compatibility)
                        api.getPreviewUrl(sessionId).then(preview => {
                            console.log('🔍 Preview API Response:', preview);
                            const indexUrl = preview.preview_urls['index.html'] || '';
                            // Add cache-busting timestamp
                            const timestamp = new Date().getTime();
                            const cacheBustedUrl = indexUrl ? `${indexUrl.split('?')[0]}?t=${timestamp}` : '';
                            setPreviewUrl(cacheBustedUrl);
                        }).catch(err => {
                            console.error('❌ Failed to get preview URL:', err);
                        });
                    }
                } else if (sessionData.blueprint_confirmed) {
                    setStep('preview');
                    setLoading(false);
                } else if (sessionData.status === 'blueprint_generated') {
                    setStep('blueprint');
                    try {
                        const blueprintData = await api.getBlueprint(sessionId);
                        setBlueprint(blueprintData.blueprint);
                    } catch (err) {
                        console.warn('Blueprint not ready yet:', err);
                    }
                    setLoading(false);
                } else if (sessionData.status === 'answers_collected') {
                    setStep('questions');
                    try {
                        const questionsData = await api.getQuestions(sessionId);
                        setQuestions(questionsData.questions);
                        initializeDefaultAnswers(questionsData.questions);
                    } catch (err) {
                        console.warn('Questions not ready:', err);
                    }
                    setLoading(false);
                } else if (sessionData.status === 'questions_generated') {
                    const qs = await api.getQuestions(sessionId);
                    setQuestions(qs.questions);
                    initializeDefaultAnswers(qs.questions);
                    setStep('questions');
                    setLoading(false);
                } else if (sessionData.status === 'intent_processed' || sessionData.status === 'domain_identified') {
                    setStep('questions');
                    try {
                        const questionsData = await api.getQuestions(sessionId);
                        setQuestions(questionsData.questions);
                        initializeDefaultAnswers(questionsData.questions);
                    } catch (err) {
                        console.warn('Questions not ready:', err);
                    }
                    setLoading(false);
                } else {
                    // Fresh session - start with intent
                    setStep('intent');
                    setLoading(false);
                }
            } catch (err) {
                console.error('Failed to load session:', err);
                setError('Failed to load session. Please try refreshing the page.');
                setLoading(false);
            }
        }

        loadSession();
    }, [sessionId]);

    const handleAnswerChange = (questionId: string, value: unknown) => {
        setAnswers(prev => ({ ...prev, [questionId]: value }));
    };

    // Helper function to initialize answers with default values from questions
    const initializeDefaultAnswers = (questions: any[]) => {
        const defaultAnswers: Record<string, unknown> = {};
        questions.forEach((q: any) => {
            if (q.default !== undefined) {
                defaultAnswers[q.id] = q.default;
            }
        });
        if (Object.keys(defaultAnswers).length > 0) {
            setAnswers(prev => ({ ...prev, ...defaultAnswers }));
        }
    };



    const handleNextQuestion = () => {
        if (currentQuestionIndex < questions.length - 1) {
            setCurrentQuestionIndex(prev => prev + 1);
        } else {
            handleSubmitAnswers();
        }
    };

    const handlePreviousQuestion = () => {
        if (currentQuestionIndex > 0) {
            setCurrentQuestionIndex(prev => prev - 1);
        }
    };

    const isCurrentQuestionAnswered = () => {
        const q = questions[currentQuestionIndex];
        if (!q) return false;
        if (!q.required) return true;
        const answer = answers[q.id];
        if (answer === undefined || answer === '' || (Array.isArray(answer) && answer.length === 0)) return false;
        return true;
    };

    const handleSubmitIntent = async () => {
        if (!intentText.trim()) return;

        try {
            setLoading(true);
            // Process intent with backend
            await api.processIntent(sessionId, intentText);
            // Get questions
            const questionsData = await api.getQuestions(sessionId);
            setQuestions(questionsData.questions);
            initializeDefaultAnswers(questionsData.questions);

            setCurrentQuestionIndex(0);
            setStep('questions');
        } catch (err) {
            console.error('Failed to process intent:', err);
            setError('Failed to process your request. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const handleSubmitAnswers = async () => {
        try {
            setLoading(true);
            await api.submitAnswers(sessionId, answers);

            // Get Markdown blueprint
            const blueprintData = await api.getBlueprintMarkdown(sessionId);
            setBlueprintMarkdown(blueprintData.blueprint_markdown);

            // Get random themes
            const themesData = await api.getRandomThemes(sessionId);
            setThemes(themesData.themes);
            if (themesData.themes.length > 0) {
                setSelectedTheme(themesData.themes[0]);
            }

            // Get Google Fonts
            try {
                const fontsData = await api.getGoogleFonts(20);
                setFonts(fontsData.fonts);
            } catch (e) {
                console.warn('Failed to load fonts:', e);
            }

            setStep('blueprint');
        } catch (err) {
            console.error('Failed to submit answers:', err);
            setError('Failed to submit answers. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const handleRefreshThemes = async () => {
        try {
            setLoadingThemes(true);
            const themesData = await api.getRandomThemes(sessionId);
            setThemes(themesData.themes);
            if (themesData.themes.length > 0) {
                setSelectedTheme(themesData.themes[0]);
            }
        } catch (err) {
            console.error('Failed to refresh themes:', err);
        } finally {
            setLoadingThemes(false);
        }
    };

    const handleConfirmBlueprint = async () => {
        try {
            setGenerating(true);
            // Confirm blueprint with selected theme and font
            await api.confirmBlueprint(sessionId, selectedTheme || undefined, selectedFont);
            // Then generate the website
            const result = await api.generateWebsite(sessionId);
            // Use actual R2 URL (already complete, don't prepend API URL)
            // Use actual R2 URL (already complete, don't prepend API URL)
            const fallbackUrl = Object.values(result.preview_urls)[0] || '';
            const mainUrl = result.preview_urls['index.html'] || fallbackUrl;
            setPreviewUrl(mainUrl);
            setStep('preview');
        } catch (err) {
            console.error('Failed to generate website:', err);
            setError('Failed to generate website. Please try again.');
        } finally {
            setGenerating(false);
        }
    };

    const handleDownload = async () => {
        try {
            const blob = await api.downloadProject(sessionId);
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `website-${sessionId}.zip`;
            a.click();
            URL.revokeObjectURL(url);
        } catch (err) {
            console.error('Failed to download:', err);
        }
    };

    const handlePublish = async () => {
        setShowPublishModal(true);
        setIsPublishing(true);

        // Simulate publish process (2-3 seconds)
        await new Promise(resolve => setTimeout(resolve, 2500));

        setIsPublishing(false);
    };

    const copyPublishUrl = async () => {
        try {
            await navigator.clipboard.writeText(previewUrl.split('?')[0]); // Remove cache-busting param
            alert('Link copied! Share it with anyone.');
        } catch (err) {
            console.error('Failed to copy:', err);
        }
    };

    const handleSendMessage = async (message?: string, file?: File) => {
        const textToSend = typeof message === 'string' ? message : chatMessage;

        if ((!textToSend.trim() && !file) || isTyping) return;

        setChatMessage('');

        // TODO: Handle file upload if backend supports it. For now we just send text.
        // If there's a file, we might want to notify the user or handle it.
        const displayContent = file ? `${textToSend} [Attached: ${file.name}]` : textToSend;

        setChatHistory(prev => [...prev, { role: 'user', content: displayContent }]);
        setIsTyping(true);

        // Auto-scroll to bottom
        setTimeout(() => {
            const chatContainer = document.querySelector(`.${styles.chatMessages}`);
            if (chatContainer) {
                chatContainer.scrollTop = chatContainer.scrollHeight;
            }
        }, 100);

        try {
            const result = await api.chatEdit(sessionId, textToSend); // Only sending text for now
            setIsTyping(false);
            setChatHistory(prev => [...prev, { role: 'ai', content: result.message }]);

            if (result.success && result.preview_url) {
                // Force iframe reload with timestamp
                const timestamp = new Date().getTime();
                setPreviewUrl(`${result.preview_url}?t=${timestamp}`);

                // 🚀 Also force iframe reload to ensure changes are visible
                setTimeout(() => {
                    if (iframeRef.current) {
                        iframeRef.current.src = `${result.preview_url}?t=${timestamp}`;
                    }
                }, 100);
            }

            // Auto-scroll after AI response
            setTimeout(() => {
                const chatContainer = document.querySelector(`.${styles.chatMessages}`);
                if (chatContainer) {
                    chatContainer.scrollTop = chatContainer.scrollHeight;
                }
            }, 100);
        } catch (err) {
            console.error('Chat edit failed:', err);
            setIsTyping(false);
            setChatHistory(prev => [...prev, {
                role: 'ai',
                content: 'Sorry, I couldn\'t process that request. Please try again.'
            }]);
        }
    };

    const handleThemeChange = (field: string, value: string) => {
        if (!blueprint) return;
        setBlueprint(prev => {
            if (!prev) return null;
            return {
                ...prev,
                theme: {
                    ...prev.theme!,
                    [field]: value
                }
            };
        });
    };

    const handlePagesUpdate = () => {
        // Reload preview when pages are updated
        if (previewUrl) {
            const timestamp = new Date().getTime();
            setPreviewUrl(`${previewUrl.split('?')[0]}?t=${timestamp}`);
        }
    };

    if (loading) {
        return (
            <div className={styles.loadingScreen}>
                <div className={styles.spinner}></div>
                <p>Creating website blueprint...</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className={styles.errorScreen}>
                <h2>Oops!</h2>
                <p>{error}</p>
                <a href="/" className="btn btn-primary">Start Over</a>
            </div>
        );
    }

    return (
        <div className={styles.builder}>
            {/* Header */}
            <header className={styles.header}>
                <a href="/" className={styles.logo}>
                    <span className={styles.logoIcon}>✦</span>
                    NCD INAI
                </a>
                <div className={styles.steps}>
                    <div className={`${styles.stepIndicator} ${step === 'intent' ? styles.active : ''} ${['questions', 'blueprint', 'preview'].includes(step) ? styles.completed : ''}`}>
                        <span>1</span> Intent
                    </div>
                    <div className={styles.stepDivider}></div>
                    <div className={`${styles.stepIndicator} ${step === 'questions' ? styles.active : ''} ${['blueprint', 'preview'].includes(step) ? styles.completed : ''}`}>
                        <span>2</span> Questions
                    </div>
                    <div className={styles.stepDivider}></div>
                    <div className={`${styles.stepIndicator} ${step === 'blueprint' ? styles.active : ''} ${step === 'preview' ? styles.completed : ''}`}>
                        <span>3</span> Blueprint
                    </div>
                    <div className={styles.stepDivider}></div>
                    <div className={`${styles.stepIndicator} ${step === 'preview' ? styles.active : ''}`}>
                        <span>4</span> Preview
                    </div>
                </div>
                <div className={styles.headerActions}>
                    <div className={styles.authButtons}>
                        <SignedOut>
                            <SignInButton mode="modal">
                                <button className={styles.signInBtn}>
                                    <span>👤</span>
                                    <span>Sign In</span>
                                </button>
                            </SignInButton>
                            <SignUpButton mode="modal">
                                <button className={styles.signUpBtn}>
                                    <span>Sign Up</span>
                                    <span>→</span>
                                </button>
                            </SignUpButton>
                        </SignedOut>
                        <SignedIn>
                            <a href="/dashboard" className={styles.dashboardLink}>
                                ← Dashboard
                            </a>
                            <UserButton afterSignOutUrl="/" />
                        </SignedIn>
                    </div>
                    {step === 'preview' && (
                        <>
                            <button onClick={handlePublish} className={styles.publishBtn}>
                                🚀 Publish
                            </button>
                            <button onClick={handleDownload} className={styles.downloadBtn}>
                                ⬇ Download
                            </button>
                        </>
                    )}
                </div>
            </header>

            {/* Publish Modal */}
            {showPublishModal && (
                <div className={styles.modalOverlay} onClick={() => !isPublishing && setShowPublishModal(false)}>
                    <div className={styles.publishModal} onClick={e => e.stopPropagation()}>
                        {isPublishing ? (
                            <div className={styles.publishLoading}>
                                <div className={styles.spinner}></div>
                                <h3>🚀 Publishing your website...</h3>
                                <p>Making it live for everyone!</p>
                            </div>
                        ) : (
                            <div className={styles.publishSuccess}>
                                <h3>✅ Your website is live!</h3>
                                <p>Share this link with anyone:</p>
                                <div className={styles.publishUrlBox}>
                                    <input
                                        type="text"
                                        value={previewUrl.split('?')[0]}
                                        readOnly
                                        className={styles.publishUrlInput}
                                    />
                                    <button onClick={copyPublishUrl} className={styles.copyBtn}>
                                        📋 Copy
                                    </button>
                                </div>
                                <button
                                    onClick={() => window.open(previewUrl.split('?')[0], '_blank')}
                                    className={styles.visitBtn}
                                >
                                    🌐 Visit Website
                                </button>
                                <button
                                    onClick={() => setShowPublishModal(false)}
                                    className={styles.closeModalBtn}
                                >
                                    Close
                                </button>
                            </div>
                        )}
                    </div>
                </div>
            )}

            <main className={styles.main}>
                {/* Intent Step */}
                {step === 'intent' && (
                    <div className={styles.questionsContainer}>
                        <div className={styles.questionsHeader}>
                            <h1>✨ What kind of website do you want to create?</h1>
                            <p>Describe your vision and our AI will bring it to life in seconds</p>
                        </div>

                        <div className={styles.intentBox}>
                            <textarea
                                className={styles.intentTextarea}
                                value={intentText}
                                onChange={(e) => setIntentText(e.target.value)}
                                placeholder="Example: I need a modern restaurant website with an interactive menu, photo gallery, and online booking system... or I want a photography portfolio with a stunning gallery and contact form..."
                                rows={7}
                                autoFocus
                            />

                            <div className={styles.examplePrompts}>
                                <p>✨ Quick Start Templates</p>
                                <div className={styles.exampleGrid}>
                                    <button onClick={() => setIntentText("Create a modern restaurant website with full menu display, online reservation system, and photo gallery showcasing our dishes")}>
                                        <span className={styles.exampleIcon}>🍽️</span>
                                        <div>
                                            <strong>Restaurant Website</strong>
                                            <div className={styles.mnTextSecondary}>Menu, reservations & gallery</div>
                                        </div>
                                    </button>
                                    <button onClick={() => setIntentText("Build a stunning photography portfolio with an elegant gallery, about page, and contact form for booking sessions")}>
                                        <span className={styles.exampleIcon}>📸</span>
                                        <div>
                                            <strong>Photography Portfolio</strong>
                                            <div className={styles.mnTextSecondary}>Showcase your work beautifully</div>
                                        </div>
                                    </button>
                                    <button onClick={() => setIntentText("Design a professional real estate agency website with property listings, search filters, and agent profiles")}>
                                        <span className={styles.exampleIcon}>🏠</span>
                                        <div>
                                            <strong>Real Estate Platform</strong>
                                            <div className={styles.mnTextSecondary}>Property listings & search</div>
                                        </div>
                                    </button>
                                    <button onClick={() => setIntentText("Develop an e-commerce store for selling handmade products with shopping cart and checkout functionality")}>
                                        <span className={styles.exampleIcon}>🛍️</span>
                                        <div>
                                            <strong>E-commerce Store</strong>
                                            <div className={styles.mnTextSecondary}>Sell products online</div>
                                        </div>
                                    </button>
                                </div>
                            </div>
                        </div>

                        <div className={styles.questionsFooter}>
                            <button
                                className={styles.submitBtn}
                                onClick={handleSubmitIntent}
                                disabled={loading || !intentText.trim()}
                            >
                                {loading ? (
                                    <>
                                        <span className={styles.spinnerSmall}></span>
                                        Processing your request...
                                    </>
                                ) : (
                                    <>
                                        Continue
                                        <span style={{ marginLeft: '0.5rem' }}>→</span>
                                    </>
                                )}
                            </button>
                        </div>
                    </div>
                )}

                {/* Questions Step */}
                {step === 'questions' && questions.length > 0 && (
                    <div className={styles.questionsContainer}>
                        <div className={styles.questionsHeader}>
                            <h1>Step {currentQuestionIndex + 1} of {questions.length}</h1>
                            <p>Help us customize your website</p>

                            <div className={styles.progressBarContainer}>
                                <div
                                    className={styles.progressBar}
                                    style={{ width: `${((currentQuestionIndex + 1) / questions.length) * 100}%` }}
                                ></div>
                            </div>
                        </div>

                        <div className={styles.questionsList}>
                            {/* We reuse questionsList class but now it holds just one active card */}
                            {(() => {
                                const q = questions[currentQuestionIndex];
                                return (
                                    <div key={q.id} className={`${styles.questionCard} ${styles.activeQuestion}`}>
                                        <label className={styles.questionLabel}>
                                            {q.question}
                                            {q.required && <span className={styles.optional}> *</span>}
                                            {!q.required && <span className={styles.optional}> (optional)</span>}
                                        </label>

                                        {q.type === 'text' && (
                                            <input
                                                type="text"
                                                className={styles.input}
                                                value={(answers[q.id] as string) || ''}
                                                onChange={(e) => handleAnswerChange(q.id, e.target.value)}
                                                onKeyDown={(e) => {
                                                    if (e.key === 'Enter' && !e.shiftKey) {
                                                        e.preventDefault();
                                                        if (isCurrentQuestionAnswered() || !questions[currentQuestionIndex]?.required) {
                                                            handleNextQuestion();
                                                        }
                                                    }
                                                }}
                                                placeholder={q.placeholder}
                                                autoFocus
                                            />
                                        )}

                                        {q.type === 'textarea' && (
                                            <textarea
                                                className={styles.textarea}
                                                value={(answers[q.id] as string) || ''}
                                                onChange={(e) => handleAnswerChange(q.id, e.target.value)}
                                                onKeyDown={(e) => {
                                                    // Ctrl+Enter or Cmd+Enter to go to next question
                                                    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
                                                        e.preventDefault();
                                                        if (isCurrentQuestionAnswered() || !questions[currentQuestionIndex]?.required) {
                                                            handleNextQuestion();
                                                        }
                                                    }
                                                }}
                                                placeholder={q.placeholder}
                                                autoFocus
                                            />
                                        )}

                                        {q.type === 'select' && (
                                            <div className={styles.customSelectWrapper}>
                                                <button
                                                    type="button"
                                                    className={`${styles.customSelectTrigger} ${isDropdownOpen ? styles.open : ''}`}
                                                    onClick={() => setIsDropdownOpen(!isDropdownOpen)}
                                                >
                                                    <span>{(answers[q.id] as string) || 'Select an option...'}</span>
                                                    <ChevronDown size={20} className={`${styles.selectArrow} ${isDropdownOpen ? styles.rotated : ''}`} />
                                                </button>

                                                {isDropdownOpen && (
                                                    <div className={styles.customSelectMenu}>
                                                        {q.options?.map(opt => (
                                                            <div
                                                                key={opt}
                                                                className={`${styles.customSelectOption} ${answers[q.id] === opt ? styles.selected : ''}`}
                                                                onClick={() => {
                                                                    handleAnswerChange(q.id, opt);
                                                                    setIsDropdownOpen(false);
                                                                }}
                                                            >
                                                                <span>{opt}</span>
                                                                {answers[q.id] === opt && <Check size={16} className={styles.checkIcon} />}
                                                            </div>
                                                        ))}
                                                    </div>
                                                )}
                                            </div>
                                        )}

                                        {q.type === 'multiselect' && (
                                            <div className={styles.multiselect}>
                                                {/* Get all selected items including custom ones */}
                                                {(() => {
                                                    const selectedItems = (answers[q.id] as string[]) || [];
                                                    const allOptions = [...(q.options || []), ...selectedItems.filter(item => !(q.options || []).includes(item))];

                                                    return allOptions.map(opt => {
                                                        const isSelected = selectedItems.includes(opt);
                                                        const isCustom = !(q.options || []).includes(opt);
                                                        return (
                                                            <label key={opt} className={`${styles.optionBtn} ${isSelected ? styles.selected : ''} ${isCustom ? styles.customOption : ''}`}>
                                                                <input
                                                                    type="checkbox"
                                                                    className={styles.hiddenInput}
                                                                    checked={isSelected}
                                                                    onChange={(e) => {
                                                                        const current = (answers[q.id] as string[]) || [];
                                                                        const updated = e.target.checked
                                                                            ? [...current, opt]
                                                                            : current.filter(v => v !== opt);
                                                                        handleAnswerChange(q.id, updated);
                                                                    }}
                                                                />
                                                                <div className={styles.optionContent}>
                                                                    <div className={`
                                                                        ${styles.checkboxIndicator} 
                                                                        ${isSelected ? styles.checked : ''}
                                                                    `}>
                                                                        {isSelected && <Check size={14} strokeWidth={3} />}
                                                                    </div>
                                                                    <span>{opt}</span>
                                                                </div>
                                                            </label>
                                                        );
                                                    });
                                                })()}

                                                {/* Custom input to add new options */}
                                                <div className={styles.customInputWrapper}>
                                                    <input
                                                        type="text"
                                                        className={styles.customOptionInput}
                                                        value={customInput}
                                                        onChange={(e) => setCustomInput(e.target.value)}
                                                        placeholder="Add custom option..."
                                                        onKeyDown={(e) => {
                                                            if (e.key === 'Enter' && customInput.trim()) {
                                                                e.preventDefault();
                                                                const current = (answers[q.id] as string[]) || [];
                                                                if (!current.includes(customInput.trim())) {
                                                                    handleAnswerChange(q.id, [...current, customInput.trim()]);
                                                                }
                                                                setCustomInput('');
                                                            }
                                                        }}
                                                    />
                                                    <button
                                                        type="button"
                                                        className={styles.addCustomBtn}
                                                        onClick={() => {
                                                            if (customInput.trim()) {
                                                                const current = (answers[q.id] as string[]) || [];
                                                                if (!current.includes(customInput.trim())) {
                                                                    handleAnswerChange(q.id, [...current, customInput.trim()]);
                                                                }
                                                                setCustomInput('');
                                                            }
                                                        }}
                                                        disabled={!customInput.trim()}
                                                    >
                                                        + Add
                                                    </button>
                                                </div>
                                            </div>
                                        )}

                                        {q.type === 'yesno' && (
                                            <div className={styles.yesno}>
                                                <button
                                                    className={`${styles.yesnoBtn} ${answers[q.id] === true ? styles.selected : ''}`}
                                                    onClick={() => handleAnswerChange(q.id, true)}
                                                >
                                                    Yes
                                                </button>
                                                <button
                                                    className={`${styles.yesnoBtn} ${answers[q.id] === false ? styles.selected : ''}`}
                                                    onClick={() => handleAnswerChange(q.id, false)}
                                                >
                                                    No
                                                </button>
                                            </div>
                                        )}

                                        {q.type === 'text_and_select' && (
                                            <div className={styles.textAndSelectWrapper}>
                                                <textarea
                                                    className={styles.textarea}
                                                    value={(answers[q.id] as string) || ''}
                                                    onChange={(e) => handleAnswerChange(q.id, e.target.value)}
                                                    placeholder={q.placeholder || "Type here or select suggestions below..."}
                                                    onKeyDown={(e) => {
                                                        if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
                                                            e.preventDefault();
                                                            handleNextQuestion();
                                                        }
                                                    }}
                                                />
                                                {q.options && q.options.length > 0 && (
                                                    <div className={styles.chipContainer}>
                                                        {q.options.map((opt) => (
                                                            <button
                                                                key={opt}
                                                                type="button"
                                                                className={styles.chipBtn}
                                                                onClick={() => {
                                                                    const currentVal = (answers[q.id] as string) || '';
                                                                    if (!currentVal) {
                                                                        handleAnswerChange(q.id, opt);
                                                                    } else {
                                                                        // Smart append: check if already exists to avoid duplicates
                                                                        if (!currentVal.toLowerCase().includes(opt.toLowerCase())) {
                                                                            const separator = currentVal.trim().endsWith(',') ? ' ' : ', ';
                                                                            handleAnswerChange(q.id, currentVal.trim() + separator + opt);
                                                                        }
                                                                    }
                                                                }}
                                                            >
                                                                + {opt}
                                                            </button>
                                                        ))}
                                                    </div>
                                                )}
                                            </div>
                                        )}
                                    </div>
                                );
                            })()}
                        </div>

                        {!isDropdownOpen && (
                            <div className={styles.questionsFooter}>
                                {currentQuestionIndex > 0 && (
                                    <button
                                        className={styles.backBtn}
                                        onClick={handlePreviousQuestion}
                                        disabled={loading}
                                    >
                                        <ChevronLeft size={18} />
                                        <span>Back</span>
                                    </button>
                                )}

                                <button
                                    className={styles.submitBtn}
                                    onClick={handleNextQuestion}
                                    disabled={loading || (questions[currentQuestionIndex]?.required && !isCurrentQuestionAnswered())}
                                >
                                    {loading ? (
                                        <>
                                            <span className={styles.spinnerSmall}></span>
                                            Processing...
                                        </>
                                    ) : (
                                        currentQuestionIndex === questions.length - 1 ? (
                                            <>Create Blueprint <ChevronRight size={18} /></>
                                        ) : (
                                            <>Next Question <ChevronRight size={18} /></>
                                        )
                                    )}
                                </button>
                            </div>
                        )}
                    </div>
                )}

                {/* Blueprint Step */}
                {step === 'blueprint' && blueprintMarkdown && (
                    <div className={styles.blueprintContainer}>
                        <div className={styles.blueprintHeader}>
                            <h1>Your Website Blueprint</h1>
                            <p>Review the plan and customize your theme</p>
                        </div>

                        <div className={styles.blueprintContent}>
                            {/* Left Side: Markdown Preview */}
                            <div className={styles.planView}>
                                <MarkdownPreview content={blueprintMarkdown} />
                            </div>

                            {/* Right Side: Theme Customization */}
                            <div className={styles.themePanel}>
                                <ThemeSelector
                                    themes={themes}
                                    selectedTheme={selectedTheme}
                                    onSelect={setSelectedTheme}
                                    onRefresh={handleRefreshThemes}
                                    isLoading={loadingThemes}
                                />

                                <GoogleFontSelector
                                    fonts={fonts}
                                    selectedFont={selectedFont}
                                    onSelect={setSelectedFont}
                                    isLoading={loading}
                                />

                                {/* Selected Theme Preview */}
                                {selectedTheme && (
                                    <div className={styles.selectedThemePreview}>
                                        <h4>Selected: {selectedTheme.name}</h4>
                                        <div className={styles.colorSwatches}>
                                            <div className={styles.swatch} style={{ background: selectedTheme.colors.primaryColor }}>
                                                <span>Primary</span>
                                            </div>
                                            <div className={styles.swatch} style={{ background: selectedTheme.colors.secondaryColor }}>
                                                <span>Secondary</span>
                                            </div>
                                            <div className={styles.swatch} style={{ background: selectedTheme.colors.accentColor }}>
                                                <span>Accent</span>
                                            </div>
                                        </div>
                                        <p className={styles.fontInfo} style={{ fontFamily: selectedFont }}>
                                            Font: {selectedFont}
                                        </p>
                                    </div>
                                )}
                            </div>
                        </div>

                        <div className={styles.blueprintFooter}>
                            <button
                                className={styles.submitBtn}
                                onClick={handleConfirmBlueprint}
                                disabled={generating || !selectedTheme}
                            >
                                {generating ? (
                                    <>
                                        <span className={styles.spinnerSmall}></span>
                                        Building your website...
                                    </>
                                ) : (
                                    'Confirm & Generate Website →'
                                )}
                            </button>
                        </div>
                    </div>
                )}

                {/* Preview Step */}
                {step === 'preview' && (
                    <div className={`${styles.previewContainer} ${viewMode === 'code' ? styles.codeMode : ''}`}>
                        <div className={styles.previewPanel} style={{ width: viewMode === 'code' ? '65%' : `${previewWidth}%` }}>
                            <div className={styles.previewHeader}>
                                <div className={styles.deviceButtons}>
                                    <button
                                        className={`${styles.deviceBtn} ${deviceMode === 'desktop' && viewMode === 'preview' ? styles.active : ''}`}
                                        onClick={() => { setDeviceMode('desktop'); setViewMode('preview'); }}
                                    >
                                        💻 Desktop
                                    </button>
                                    <button
                                        className={`${styles.deviceBtn} ${deviceMode === 'mobile' && viewMode === 'preview' ? styles.active : ''}`}
                                        onClick={() => { setDeviceMode('mobile'); setViewMode('preview'); }}
                                    >
                                        📱 Mobile
                                    </button>
                                    <div className={styles.divider}></div>
                                    <button
                                        className={`${styles.deviceBtn} ${viewMode === 'preview' ? styles.active : ''}`}
                                        onClick={() => setViewMode('preview')}
                                    >
                                        👁️ Preview
                                    </button>
                                    <button
                                        className={`${styles.deviceBtn} ${viewMode === 'code' ? styles.active : ''}`}
                                        onClick={() => setViewMode('code')}
                                    >
                                        💻 Code
                                    </button>
                                </div>
                                {viewMode === 'preview' && (
                                    <div className={styles.previewUrl}>
                                        <span className={styles.previewUrlText}>{previewUrl}</span>
                                        {previewUrl && (
                                            <button
                                                className={styles.openExternalBtn}
                                                onClick={() => window.open(previewUrl, '_blank')}
                                                title="Open in new tab"
                                            >
                                                <ExternalLink size={16} />
                                            </button>
                                        )}
                                    </div>
                                )}
                            </div>

                            {viewMode === 'preview' ? (
                                <div className={`${styles.previewWrapper} ${deviceMode === 'mobile' ? styles.mobileMode : ''}`}>
                                    {previewUrl ? (
                                        <iframe
                                            ref={iframeRef}
                                            src={previewUrl}
                                            className={styles.previewFrame}
                                            title="Website Preview"
                                        />
                                    ) : (
                                        <div className={styles.previewPlaceholder}>
                                            <div className={styles.spinner}></div>
                                            <p>Generating your website preview...</p>
                                        </div>
                                    )}
                                </div>
                            ) : (
                                <div className={styles.codeEditorWrapper}>
                                    <MonacoCodeViewer sessionId={sessionId} />
                                </div>
                            )}
                        </div>

                        {/* Resize Divider */}
                        {viewMode === 'preview' && (
                            <div
                                className={styles.resizeDivider}
                                onMouseDown={handleMouseDown}
                                style={{ cursor: isResizing ? 'ew-resize' : 'col-resize' }}
                            >
                                <div className={styles.resizeHandle}></div>
                            </div>
                        )}

                        {/* Chat Panel - Show in both Preview and Code modes */}
                        <div className={styles.chatPanel} style={{ width: viewMode === 'preview' ? `${100 - previewWidth}%` : '35%' }}>
                            <div className={styles.chatHeader}>
                                <h3>💬 AI Website Editor</h3>
                                {chatHistory.length > 0 && (
                                    <button
                                        onClick={handleClearChat}
                                        className={styles.clearChatBtn}
                                        title="Clear Chat History"
                                        style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#6b7280' }}
                                    >
                                        <Trash2 size={16} />
                                    </button>
                                )}
                            </div>

                            <div className={styles.featurePanel}>
                                <div className={styles.chatMessages}>
                                    {chatHistory.length === 0 ? (
                                        <div className={styles.chatWelcome}>
                                            <p>✨ AI Website Editor</p>
                                            <p>Tell me what you want to change - anything!</p>
                                            <button onClick={() => setChatMessage("Add a hero section with a big heading and button")}>
                                                "Add hero section"
                                            </button>
                                            <button onClick={() => setChatMessage("Add 3 images in a gallery")}>
                                                "Add image gallery"
                                            </button>
                                            <button onClick={() => setChatMessage("Add a contact form with name, email and message fields")}>
                                                "Add contact form"
                                            </button>
                                            <button onClick={() => setChatMessage("Make it look more modern with gradients")}>
                                                "Make it modern"
                                            </button>
                                            <button onClick={() => setChatMessage("Add a features section with 3 cards")}>
                                                "Add features section"
                                            </button>
                                        </div>
                                    ) : (
                                        <>
                                            {chatHistory.map((msg, i) => (
                                                <div key={i} className={`${styles.chatMessage} ${styles[msg.role]} ${styles.slideIn}`}>
                                                    {msg.content}
                                                </div>
                                            ))}
                                            {isTyping && (
                                                <div className={`${styles.chatMessage} ${styles.ai} ${styles.slideIn}`}>
                                                    <ShiningText text="AI is thinking..." />
                                                </div>
                                            )}
                                        </>
                                    )}
                                </div>

                                <div className={styles.chatInput}>
                                    <AIInputWithFile
                                        onSubmit={(msg, file) => handleSendMessage(msg, file)}
                                        value={chatMessage}
                                        onChange={setChatMessage}
                                        placeholder="Say anything - add sections, insert images..."
                                        className="w-full"
                                    />
                                </div>
                            </div>
                        </div>
                    </div>
                )}
            </main>
        </div>
    );
}
