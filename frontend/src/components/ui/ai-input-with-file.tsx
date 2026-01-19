"use client";

import { ArrowUp, Paperclip, X, FileUp } from "lucide-react";
import { useState } from "react";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";
import { useFileInput } from "@/components/hooks/use-file-input";
import { useAutoResizeTextarea } from "@/components/hooks/use-auto-resize-textarea";

interface FileDisplayProps {
    fileName: string;
    onClear: () => void;
}

function FileDisplay({ fileName, onClear }: FileDisplayProps) {
    return (
        <div className="flex items-center gap-3 bg-gradient-to-r from-violet-500/10 to-fuchsia-500/10 w-fit px-4 py-2 rounded-xl group border border-violet-500/20">
            <FileUp className="w-4 h-4 text-violet-400" />
            <span className="text-sm font-medium text-white/90">{fileName}</span>
            <button
                type="button"
                onClick={onClear}
                className="ml-1 p-1 rounded-full hover:bg-white/10 transition-colors"
            >
                <X className="w-3.5 h-3.5 text-white/70 hover:text-white" />
            </button>
        </div>
    );
}

interface AIInputWithFileProps {
    id?: string;
    placeholder?: string;
    minHeight?: number;
    maxHeight?: number;
    accept?: string;
    maxFileSize?: number;
    onSubmit?: (message: string, file?: File | undefined) => void;
    className?: string;
    value?: string;
    onChange?: (value: string) => void;
}

export function AIInputWithFile({
    id = "ai-input-with-file",
    placeholder = "Describe your dream website...",
    minHeight = 60,
    maxHeight = 200,
    accept = "image/*",
    maxFileSize = 5,
    onSubmit,
    className,
    value,
    onChange
}: AIInputWithFileProps) {
    const [internalInputValue, setInternalInputValue] = useState<string>("");
    const [isFocused, setIsFocused] = useState(false);

    const inputValue = value !== undefined ? value : internalInputValue;

    const { fileName, fileInputRef, handleFileSelect, clearFile, selectedFile } =
        useFileInput({ accept, maxSize: maxFileSize });

    const { textareaRef, adjustHeight } = useAutoResizeTextarea({
        minHeight,
        maxHeight,
    });

    const handleSubmit = () => {
        if (inputValue.trim() || selectedFile) {
            onSubmit?.(inputValue, selectedFile);

            if (value === undefined) {
                setInternalInputValue("");
            }
            clearFile();
            adjustHeight(true);
        }
    };

    const handleTextChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
        const newVal = e.target.value;
        if (onChange) {
            onChange(newVal);
        } else {
            setInternalInputValue(newVal);
        }
        adjustHeight();
    };

    const hasContent = inputValue.trim() || selectedFile;

    return (
        <div className={cn("w-full py-3 px-4", className)}>
            <div className="relative max-w-2xl w-full mx-auto flex flex-col gap-3">
                {fileName && <FileDisplay fileName={fileName} onClear={clearFile} />}

                {/* Main Input Container */}
                <div
                    className={cn(
                        "relative flex items-end rounded-2xl transition-all duration-300 ease-out",
                        "bg-gradient-to-b from-[#1a1a1f] to-[#0e0e11]",
                        "border-2",
                        isFocused
                            ? "border-violet-500/50 shadow-[0_0_30px_rgba(139,92,246,0.15)]"
                            : "border-white/10 hover:border-white/20"
                    )}
                    style={{
                        backdropFilter: "blur(20px)",
                    }}
                >
                    {/* Gradient glow effect */}
                    {isFocused && (
                        <div className="absolute -inset-[1px] rounded-2xl bg-gradient-to-r from-violet-500/20 via-fuchsia-500/20 to-violet-500/20 -z-10 blur-sm" />
                    )}

                    {/* Attachment Button */}
                    <div
                        className={cn(
                            "flex items-center justify-center w-12 h-12 rounded-xl cursor-pointer transition-all duration-200 m-2",
                            "hover:bg-white/5 text-white/40 hover:text-violet-400"
                        )}
                        onClick={() => fileInputRef.current?.click()}
                        title="Attach file"
                    >
                        <Paperclip className="w-5 h-5" />
                    </div>

                    <input
                        type="file"
                        className="hidden"
                        ref={fileInputRef}
                        onChange={handleFileSelect}
                        accept={accept}
                    />

                    {/* Textarea */}
                    <Textarea
                        id={id}
                        placeholder={placeholder}
                        className={cn(
                            "w-full bg-transparent border-none ring-0 focus-visible:ring-0 focus-visible:ring-offset-0",
                            "px-1 py-4 pr-4",
                            "text-white placeholder:text-white/30",
                            "min-h-[56px] max-h-[200px] resize-none",
                            "text-[16px] leading-relaxed font-medium tracking-wide"
                        )}
                        style={{
                            fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, sans-serif",
                        }}
                        ref={textareaRef}
                        value={inputValue}
                        onChange={handleTextChange}
                        onFocus={() => setIsFocused(true)}
                        onBlur={() => setIsFocused(false)}
                        onKeyDown={(e) => {
                            if (e.key === "Enter" && !e.shiftKey) {
                                e.preventDefault();
                                handleSubmit();
                            }
                        }}
                    />

                    {/* Submit Button */}
                    <button
                        onClick={handleSubmit}
                        disabled={!hasContent}
                        className={cn(
                            "flex items-center justify-center gap-2.5 rounded-full transition-all duration-300 m-2",
                            "font-semibold text-sm tracking-wide",
                            hasContent
                                ? "bg-gradient-to-r from-violet-500 via-fuchsia-500 to-pink-500 hover:from-violet-400 hover:via-fuchsia-400 hover:to-pink-400 text-white shadow-xl shadow-violet-500/30 hover:shadow-violet-500/40 hover:scale-[1.02] px-6 h-12"
                                : "bg-white/5 text-white/30 cursor-not-allowed px-4 h-12 border border-white/10"
                        )}
                        type="button"
                    >
                        {hasContent ? (
                            <>
                                <span>Generate</span>
                                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M13 7l5 5m0 0l-5 5m5-5H6" />
                                </svg>
                            </>
                        ) : (
                            <ArrowUp className="w-5 h-5" />
                        )}
                    </button>
                </div>
            </div>
        </div>
    );
}
