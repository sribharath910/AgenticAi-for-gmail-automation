'use client'

import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import AgentDetails from '@/components/AgentDetails'
import AgentTerminal from '@/components/AgentTerminal'
import {
  InboxIcon,
  StarIcon,
  ArchiveBoxIcon,
  ClockIcon,
  TrashIcon,
  CogIcon,
  ChevronRightIcon,
} from '@heroicons/react/24/outline'
import { cn } from '@/lib/utils'
import Skeleton from 'react-loading-skeleton'
import 'react-loading-skeleton/dist/skeleton.css'

interface Email {
  id: string
  subject: string
  sender: string
  preview: string
  category: string
  priority: number
  timestamp: string
  summary?: string
  scheduled?: string
}

const navItems = [
  { name: 'Inbox', icon: InboxIcon, category: 'ALL' },
  { name: 'Important', icon: StarIcon, category: 'IMPORTANT' },
  { name: 'Urgent', icon: StarIcon, category: 'URGENT' },
  { name: 'Scheduled', icon: ClockIcon, category: 'SCHEDULED' },
  { name: 'Archived', icon: ArchiveBoxIcon, category: 'ARCHIVED' },
  { name: 'Trash', icon: TrashIcon, category: 'TRASH' },
  { name: 'Settings', icon: CogIcon }
]

function NavItem({ name, icon: Icon, category, activeCategory, emails, onCategoryClick }: {
  name: string
  icon: React.ElementType
  category?: string
  activeCategory?: string
  emails?: Email[]
  onCategoryClick?: (category: string) => void
}) {
  const isActive = category === activeCategory
  const filteredCount = category && emails ? emails.filter(email => email.category === category).length : 0

  return (
    <motion.button
      whileHover={{ x: 4 }}
      onClick={() => category && onCategoryClick && onCategoryClick(category)}
      className={cn(
        "group flex w-full items-center px-4 py-3 rounded-xl text-sm font-medium",
        "transition-colors duration-200",
        isActive
          ? "bg-gradient-to-r from-purple-500 to-pink-500 text-white"
          : "text-gray-300 hover:bg-white/5"
      )}
    >
      <Icon className="mr-3 h-5 w-5 flex-shrink-0" />
      <span className="flex-1">{name}</span>
      {category !== undefined && category !== 'ALL' && filteredCount > 0 && (
        <span className={cn(
          "ml-3 inline-flex h-6 w-6 items-center justify-center rounded-full",
          isActive ? "bg-pink-800" : "bg-gray-800"
        )}>
          {filteredCount}
        </span>
      )}
    </motion.button>
  )
}

function EmptyState() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="text-center h-full flex items-center justify-center"
    >
      <div className="rounded-2xl bg-white/5 p-12 backdrop-blur-sm">
        <InboxIcon className="mx-auto h-12 w-12 text-purple-400/50" />
        <h3 className="mt-4 text-lg font-medium text-white">
          No emails processed
        </h3>
        <p className="mt-2 text-sm text-gray-400">
          Click the Process Emails button to get started
        </p>
      </div>
    </motion.div>
  )
}

function EmailCard({
  email,
  selected,
  onClick
}: {
  email: Email
  selected: boolean
  onClick: () => void
}) {
  return (
    <motion.div
      whileHover={{ scale: 1.01 }}
      onClick={onClick}
      className={cn(
        "p-4 cursor-pointer transition-all duration-200 rounded-xl backdrop-blur-sm",
        selected ? "bg-white/10" : "hover:bg-white/5",
        "border border-white/10"
      )}
    >
      <div className="flex items-center justify-between">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <p className="text-sm font-medium text-gray-200 truncate">
              {email.sender}
            </p>
            <span className={cn(
              "px-2 py-1 rounded-full text-xs font-medium",
              email.category === "URGENT"
                ? "bg-red-500/20 text-red-200"
                : email.category === "IMPORTANT"
                ? "bg-yellow-500/20 text-yellow-200"
                : "bg-blue-500/20 text-blue-200"
            )}>
              {email.category}
            </span>
          </div>
          <h3 className="mt-1 text-base font-semibold text-white">
            {email.subject}
          </h3>
          <p className="mt-1 text-sm text-gray-400 line-clamp-2">
            {email.preview}
          </p>
        </div>
        <ChevronRightIcon className="h-5 w-5 text-gray-500" />
      </div>
    </motion.div>
  )
}

export default function HomePage() {
  const [loading, setLoading] = useState(false)
  const [emails, setEmails] = useState<Email[]>([])
  const [selectedEmail, setSelectedEmail] = useState<string | null>(null)
  const [processingStage, setProcessingStage] = useState(0)
  const [activeCategory, setActiveCategory] = useState('ALL')
  const [error, setError] = useState<string | null>(null)

  const processingStages = [
    "Analyzing email patterns...",
    "Identifying priorities...",
    "Categorizing messages...",
    "Organizing your inbox...",
    "Applying AI processing..."
  ]

  useEffect(() => {
    if (loading) {
      const interval = setInterval(() => {
        setProcessingStage((prev) => (prev + 1) % processingStages.length)
      }, 2000)
      return () => clearInterval(interval)
    }
  }, [loading])

  const processEmails = async () => {
    setLoading(true)
    setError(null)
    try {
  const response = await fetch('http://localhost:5000/api/process-emails', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to process emails')
      }
      
      const data = await response.json()
      const processedEmails = data.emails || []
      setEmails(processedEmails)
      
      // Show success notification
      showNotification(`Processed ${processedEmails.length} emails successfully`, 'success')
      
    } catch (error) {
      console.error('Error processing emails:', error)
      const message = error instanceof Error ? error.message : 'Failed to process emails'
      setError(message)
      showNotification(message, 'error')
    } finally {
      setLoading(false)
    }
  }

  // Auto-fetch emails once on initial page load so the UI shows automation results
  useEffect(() => {
    processEmails()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const showNotification = (message: string, type: 'success' | 'error') => {
    const notification = document.createElement('div')
    notification.className = `fixed top-4 right-4 ${
      type === 'success' ? 'bg-green-500/90' : 'bg-red-500/90'
    } text-white px-6 py-3 rounded-lg shadow-lg backdrop-blur-sm z-50`
    notification.textContent = message
    document.body.appendChild(notification)
    setTimeout(() => notification.remove(), 3000)
  }

  const getFilteredEmails = () => {
    if (activeCategory === 'ALL') {
      return emails
    }
    return emails.filter(email => email.category === activeCategory)
  }

  const handleCategoryClick = (category: string) => {
    setActiveCategory(category)
    setSelectedEmail(null)
  }

  const selected = emails.find(e => e.id === selectedEmail) ?? null

  const refreshEmails = async () => {
    try {
  const resp = await fetch('http://localhost:5000/api/emails')
      if (!resp.ok) return
      const json = await resp.json()
      setEmails(json.emails || [])
    } catch (e) {
      // ignore
    }
  }

  const handleAction = async (action: string) => {
    if (!selected) return
    setLoading(true)
    try {
      let resp
      if (action === 'archive') {
  resp = await fetch(`http://localhost:5000/api/email/${selected.id}/archive`, { method: 'POST' })
      } else if (action === 'reply' || action === 'draft') {
  resp = await fetch(`http://localhost:5000/api/email/${selected.id}/draft`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ body: `Draft generated by assistant for: ${selected.subject}` })
        })
      } else if (action === 'schedule') {
        const scheduledAt = new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString()
  resp = await fetch(`http://localhost:5000/api/email/${selected.id}/schedule`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ scheduled_at: scheduledAt })
        })
      } else if (action === 'snooze') {
        const scheduledAt = new Date(Date.now() + 2 * 60 * 60 * 1000).toISOString()
  resp = await fetch(`http://localhost:5000/api/email/${selected.id}/schedule`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ scheduled_at: scheduledAt })
        })
      }

      if (resp && resp.ok) {
        await refreshEmails()
        showNotification(`Action '${action}' completed`, 'success')
      } else {
        const errText = resp ? await resp.text() : 'No response'
        showNotification(`Action failed: ${errText}`, 'error')
      }
    } catch (err) {
      showNotification('Action failed', 'error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <motion.div
        initial={{ x: -100, opacity: 0 }}
        animate={{ x: 0, opacity: 1 }}
        className="hidden lg:flex w-64 flex-shrink-0"
      >
        <div className="flex flex-col w-full bg-black/20 backdrop-blur-xl">
          <div className="flex h-16 items-center px-6">
            <h1 className="text-2xl font-bold bg-gradient-to-r from-purple-400 to-pink-600 bg-clip-text text-transparent">
              Email Assistant
            </h1>
          </div>
          
          <nav className="flex-1 space-y-1 px-4 py-4">
            {navItems.map((item) => (
              <NavItem
                key={item.name}
                {...item}
                activeCategory={activeCategory}
                emails={emails}
                onCategoryClick={handleCategoryClick}
              />
            ))}
          </nav>

          <div className="p-4">
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={processEmails}
              disabled={loading}
              className={cn(
                "w-full py-3 px-4 rounded-xl",
                "bg-gradient-to-r from-purple-500 via-pink-500 to-red-500",
                "text-white font-medium",
                "shadow-xl shadow-purple-500/20",
                "transition-all duration-200",
                "hover:shadow-purple-500/30 hover:brightness-110",
                "disabled:opacity-50 disabled:cursor-not-allowed"
              )}
            >
              {loading ? 'Processing...' : 'Process Emails'}
            </motion.button>
          </div>
        </div>
      </motion.div>

      {/* Main Content */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="flex-1 flex flex-col bg-black/10 backdrop-blur-sm overflow-hidden"
      >
        <main className="flex-1 overflow-y-auto p-6">
          <AnimatePresence mode="wait">
            {loading ? (
              <motion.div
                key="loading"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex flex-col items-center justify-center h-full space-y-6"
              >
                <div className="relative w-24 h-24">
                  <div className="absolute inset-0 rounded-full border-4 border-purple-500/20" />
                  <div className="absolute inset-0 rounded-full border-4 border-t-purple-500 animate-spin" />
                </div>
                <motion.p
                  key={processingStage}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  className="text-purple-200 text-lg text-center"
                >
                  {processingStages[processingStage]}
                </motion.p>
              </motion.div>
            ) : emails.length === 0 ? (
              <EmptyState />
            ) : (
              <div className="space-y-4">
                <div className="mb-6">
                  <h2 className="text-xl font-semibold text-white">
                    {activeCategory === 'ALL' ? 'All Emails' : `${activeCategory} Emails`}
                  </h2>
                  <p className="text-sm text-gray-400">
                    {getFilteredEmails().length} emails
                  </p>
                </div>
                {getFilteredEmails().map((email) => (
                  <EmailCard
                    key={email.id}
                    email={email}
                    selected={selectedEmail === email.id}
                    onClick={() => setSelectedEmail(email.id)}
                  />
                ))}
                {getFilteredEmails().length === 0 && (
                  <div className="text-center py-8">
                    <p className="text-gray-400">No emails in this category</p>
                  </div>
                )}
              </div>
            )}
          </AnimatePresence>
        </main>
      </motion.div>

      {/* Right-hand details / agent output panel */}
      <AnimatePresence>
        {selected && (
          <div className="hidden xl:flex xl:items-stretch">
            <div className="flex flex-col">
              <AgentDetails email={selected} onClose={() => setSelectedEmail(null)} onAction={handleAction} />
              <div className="px-6">
                <AgentTerminal data={selected} />
              </div>
            </div>
          </div>
        )}
      </AnimatePresence>
    </div>
  )
}
