import React, { useRef, useCallback } from 'react'

export default function ChatInput({ onSend, disabled }) {
  const textareaRef = useRef(null)

  const handleSend = useCallback(() => {
    const val = textareaRef.current?.value?.trim()
    if (!val || disabled) return
    onSend(val)
    textareaRef.current.value = ''
    textareaRef.current.style.height = 'auto'
  }, [onSend, disabled])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleInput = () => {
    const el = textareaRef.current
    el.style.height = 'auto'
    el.style.height = Math.min(el.scrollHeight, 150) + 'px'
  }

  return (
    <div className="chat-input-area">
      <div className="chat-input-wrapper">
        <div className="chat-input-box">
          <textarea
            ref={textareaRef}
            placeholder="输入问题，如：108的无缝管多少钱？"
            rows={1}
            onKeyDown={handleKeyDown}
            onInput={handleInput}
            disabled={disabled}
          />
          <button className="send-button" onClick={handleSend} disabled={disabled}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="22" y1="2" x2="11" y2="13" />
              <polygon points="22 2 15 22 11 13 2 9 22 2" />
            </svg>
          </button>
        </div>
        <div className="input-hint">按 Enter 发送，Shift + Enter 换行</div>
      </div>
    </div>
  )
}
