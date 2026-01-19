"use client"

import * as React from "react"
import { motion } from "framer-motion";

export function ShiningText({ text }: { text: string }) {
    return (
        <motion.h2
            className="bg-[linear-gradient(110deg,#9ca3af,45%,#ffffff,55%,#9ca3af)] bg-[length:250%_100%] bg-clip-text text-sm font-medium text-transparent inline-block"
            initial={{ backgroundPosition: "100% 0" }}
            animate={{ backgroundPosition: "-100% 0" }}
            transition={{
                repeat: Infinity,
                duration: 2,
                ease: "linear",
            }}
        >
            {text}
        </motion.h2>
    );
}
