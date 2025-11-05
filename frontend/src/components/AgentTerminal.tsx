"use client"

import { useState } from 'react'
import { motion } from 'framer-motion'

export default function AgentTerminal({ data }: { data: any }) {
  const [copied, setCopied] = useState(false)

  if (!data) return null

  const json = JSON.stringify(data, null, 2)

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(json)
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    } catch (e) {
      // ignore
    }
  }

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mt-4 rounded-lg bg-black/60 p-4 font-mono text-sm text-gray-200">
      <div className="flex items-center justify-between">
        <div className="text-xs text-gray-300">Agent Output</div>
        <div className="flex items-center gap-2">
          <button onClick={copy} className="text-xs bg-white/5 px-2 py-1 rounded text-gray-100">{copied ? 'Copied' : 'Copy'}</button>
        </div>
      </div>
      <pre className="mt-3 max-h-48 overflow-auto text-xs leading-snug whitespace-pre-wrap">{json}</pre>
    </motion.div>
  )
}
