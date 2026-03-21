import React, { useEffect, useRef } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { parseContentWithPriceTables } from '../utils/parsePriceTable'
import SelectablePriceTable from './SelectablePriceTable'

function TypingDots() {
  return (
    <div className="typing-dots">
      <span /><span /><span />
    </div>
  )
}

function Message({ msg, onAddToQuotation }) {
  const isUser = msg.role === 'user'
  const segments = !isUser && msg.content ? parseContentWithPriceTables(msg.content) : null
  const hasPriceTable = segments?.some(s => s.type === 'priceTable')

  return (
    <div className={`msg-row ${isUser ? 'user' : 'bot'}`}>
      <div className="msg-inner">
        <div className="msg-avatar">{isUser ? '我' : '钢'}</div>
        <div className="msg-content">
          {msg.toolBadges?.map((badge, i) => (
            <div key={i} className="tool-badge">⚡ {badge}</div>
          ))}
          {msg.isStreaming && !msg.content ? (
            <TypingDots />
          ) : isUser ? (
            <p>{msg.content}</p>
          ) : hasPriceTable ? (
            segments.map((seg, idx) =>
              seg.type === 'md' ? (
                seg.content ? (
                  <ReactMarkdown key={idx} remarkPlugins={[remarkGfm]}>
                    {seg.content}
                  </ReactMarkdown>
                ) : null
              ) : (
                <SelectablePriceTable
                  key={idx}
                  headers={seg.headers}
                  rows={seg.rows}
                  onAddToQuotation={onAddToQuotation}
                />
              )
            )
          ) : (
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
          )}
        </div>
      </div>
    </div>
  )
}

export default function MessageList({ messages, onQuickSend, onAddToQuotation }) {
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  if (messages.length === 0) {
    return (
      <div className="chat-messages">
        <div className="welcome-screen">
          <div className="welcome-logo">钢</div>
          <h2>钢管搜索智能体</h2>
          <p>查报价 · 查库存 · 问知识，开口即答</p>
          <div className="quick-actions">
            <button className="quick-btn" onClick={() => onQuickSend('108的20#无缝管什么价格？')}>
              108无缝管报价
            </button>
            <button className="quick-btn" onClick={() => onQuickSend('有没有DN200的无缝钢管库存？')}>
              DN200库存查询
            </button>
            <button className="quick-btn" onClick={() => onQuickSend('304不锈钢管和316L有什么区别？')}>
              不锈钢管对比
            </button>
            <button className="quick-btn" onClick={() => onQuickSend('镀锌管都有哪些规格和价格？')}>
              镀锌管报价
            </button>
            <button className="quick-btn" onClick={() => onQuickSend('Q345B和20#钢有什么区别？')}>
              材质对比
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="chat-messages">
      {messages.map((msg, i) => (
        <Message key={i} msg={msg} onAddToQuotation={onAddToQuotation} />
      ))}
      <div ref={bottomRef} />
    </div>
  )
}
