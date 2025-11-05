"use client"

import { motion } from 'framer-motion'
import { ChevronRightIcon } from '@heroicons/react/24/outline'
import { cn } from '@/lib/utils'

type Email = {
  id: string
  subject: string
  sender: string
  preview: string
  category: string
  priority: number
  timestamp: string
  // optional richer fields that backend may provide
  summary?: string
  scheduled?: string
}

export default function AgentDetails({
  email,
  onClose,
  onAction
}: {
  email: Email | null
  onClose: () => void
  onAction: (action: string) => void
}) {
  if (!email) return null

  const priorityLabel = email.priority === 1 ? 'High' : email.priority === 2 ? 'Medium' : 'Low'

  return (
    <motion.aside
      initial={{ x: 200, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      exit={{ x: 200, opacity: 0 }}
      className="w-96 flex-shrink-0 bg-gradient-to-b from-black/40 to-black/30 p-6 border-l border-white/10"
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1">
          <h3 className="text-lg font-semibold text-white truncate">{email.subject}</h3>
          <p className="mt-1 text-sm text-gray-400 truncate">{email.sender}</p>
        </div>
        <button
          onClick={onClose}
          className="p-2 rounded-md bg-white/5 hover:bg-white/8"
          aria-label="Close"
        >
          <ChevronRightIcon className="h-5 w-5 text-gray-300 rotate-180" />
        </button>
      </div>

      <div className="mt-4 flex items-center gap-3">
        <span className={cn(
          'inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium',
          email.category === 'URGENT' ? 'bg-red-600/20 text-red-300' :
          email.category === 'IMPORTANT' ? 'bg-yellow-600/20 text-yellow-300' :
          'bg-blue-600/20 text-blue-300'
        )}>{email.category}</span>

        <span className="px-2 py-1 rounded-md text-xs text-gray-300 bg-white/3">Priority: {priorityLabel}</span>

        <span className="ml-auto text-xs text-gray-400">{new Date(email.timestamp).toLocaleString()}</span>
      </div>

      <div className="mt-5 space-y-4">
        <div className="rounded-lg bg-white/3 p-4">
          <h4 className="text-sm font-medium text-gray-100">AI Summary</h4>
          <p className="mt-2 text-sm text-gray-200 leading-relaxed">{email.summary ?? email.preview}</p>
        </div>

        <div className="rounded-lg bg-white/3 p-4">
          <h4 className="text-sm font-medium text-gray-100">Suggested Next Step</h4>
          <p className="mt-2 text-sm text-gray-200">{email.priority === 1 ? 'Reply now — urgent' : email.priority === 2 ? 'Schedule time to handle' : 'Triage or archive'}</p>

          <div className="mt-3 flex gap-2">
            <motion.button whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.98 }} onClick={() => onAction('reply')}
              className="px-3 py-2 rounded-lg bg-gradient-to-r from-purple-500 to-pink-500 text-white text-sm shadow">
              Draft Reply
            </motion.button>
            <motion.button whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.98 }} onClick={() => onAction('snooze')}
              className="px-3 py-2 rounded-lg bg-white/5 text-white text-sm">
              Snooze
            </motion.button>
            <motion.button whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.98 }} onClick={() => onAction('schedule')}
              className="px-3 py-2 rounded-lg bg-white/5 text-white text-sm">
              Schedule
            </motion.button>
          </div>
        </div>

        <div className="rounded-lg bg-white/3 p-3">
          <h4 className="text-sm font-medium text-gray-100">Scheduling</h4>
          {email.category === 'SCHEDULED' || email.scheduled ? (
            <div className="mt-2 text-sm text-gray-200">Scheduled for: <span className="font-medium">{email.scheduled ?? new Date(email.timestamp).toLocaleString()}</span></div>
          ) : (
            <div className="mt-2 text-sm text-gray-400">Not scheduled</div>
          )}
        </div>
      </div>
    </motion.aside>
  )
}
