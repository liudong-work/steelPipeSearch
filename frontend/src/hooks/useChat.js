import { useState, useCallback, useRef } from 'react'

const API_BASE = '/api'

export function useChat() {
  const [conversations, setConversations] = useState([])
  const [activeId, setActiveId] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const abortRef = useRef(null)

  const activeConv = conversations.find(c => c.id === activeId)
  const messages = activeConv?.messages || []

  const newChat = useCallback(() => {
    const id = Date.now().toString()
    setConversations(prev => [
      { id, title: '新对话', messages: [] },
      ...prev,
    ])
    setActiveId(id)
  }, [])

  const sendMessage = useCallback(async (text) => {
    if (!text.trim() || isLoading) return

    let currentId = activeId
    if (!currentId) {
      const id = Date.now().toString()
      setConversations(prev => [
        { id, title: text.slice(0, 20), messages: [] },
        ...prev,
      ])
      setActiveId(id)
      currentId = id
    }

    const userMsg = { role: 'user', content: text }
    const botMsg = { role: 'assistant', content: '', toolBadges: [], isStreaming: true }

    setConversations(prev => prev.map(c =>
      c.id === currentId
        ? {
            ...c,
            title: c.messages.length === 0 ? text.slice(0, 20) : c.title,
            messages: [...c.messages, userMsg, botMsg],
          }
        : c
    ))
    setIsLoading(true)

    const chatHistory = conversations
      .find(c => c.id === currentId)?.messages
      .filter(m => !m.isStreaming)
      .map(m => ({ role: m.role, content: m.content })) || []

    try {
      abortRef.current = new AbortController()
      const res = await fetch(`${API_BASE}/chat/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, chat_history: chatHistory }),
        signal: abortRef.current.signal,
      })

      const reader = res.body.getReader()
      const decoder = new TextDecoder()
      let fullText = ''
      let badges = []

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        const chunk = decoder.decode(value, { stream: true })
        for (const line of chunk.split('\n')) {
          if (!line.startsWith('data: ')) continue
          const data = line.slice(6).trim()
          if (data === '[DONE]') break
          try {
            const parsed = JSON.parse(data)
            if (parsed.type === 'token') {
              fullText += parsed.content
            } else if (parsed.type === 'tool_start') {
              const names = { knowledge_search: '知识库检索', price_query: '报价查询', stock_query: '库存查询' }
              badges.push(names[parsed.tool] || parsed.tool)
            } else if (parsed.type === 'error') {
              fullText += `\n[错误: ${parsed.content}]`
            }
          } catch {}

          setConversations(prev => prev.map(c =>
            c.id === currentId
              ? {
                  ...c,
                  messages: c.messages.map((m, i) =>
                    i === c.messages.length - 1
                      ? { ...m, content: fullText, toolBadges: [...badges] }
                      : m
                  ),
                }
              : c
          ))
        }
      }

      setConversations(prev => prev.map(c =>
        c.id === currentId
          ? {
              ...c,
              messages: c.messages.map((m, i) =>
                i === c.messages.length - 1
                  ? { ...m, content: fullText, toolBadges: [...badges], isStreaming: false }
                  : m
              ),
            }
          : c
      ))
    } catch (err) {
      if (err.name !== 'AbortError') {
        setConversations(prev => prev.map(c =>
          c.id === currentId
            ? {
                ...c,
                messages: c.messages.map((m, i) =>
                  i === c.messages.length - 1
                    ? { ...m, content: `请求失败: ${err.message}`, isStreaming: false }
                    : m
                ),
              }
            : c
        ))
      }
    } finally {
      setIsLoading(false)
    }
  }, [activeId, isLoading, conversations])

  return {
    conversations,
    activeId,
    messages,
    isLoading,
    newChat,
    setActiveId,
    sendMessage,
  }
}
