import React from 'react'

export default function Sidebar({ conversations, activeId, onSelect, onNewChat, onUpload, onQuotation, onInventorySearch, open }) {
  return (
    <aside className={`sidebar${open ? ' open' : ''}`}>
      <div className="sidebar-header">
        <button className="new-chat-btn" onClick={onNewChat}>
          <span className="icon">+</span>
          新建对话
        </button>
      </div>

      <div className="sidebar-conversations">
        {conversations.map(conv => (
          <div
            key={conv.id}
            className={`conv-item${conv.id === activeId ? ' active' : ''}`}
            onClick={() => onSelect(conv.id)}
          >
            {conv.title || '新对话'}
          </div>
        ))}
        {conversations.length === 0 && (
          <div style={{ padding: '20px 12px', color: 'var(--text-sidebar-muted)', fontSize: 13 }}>
            暂无对话记录
          </div>
        )}
      </div>

      <div className="sidebar-footer">
        <button className="upload-btn-sidebar" onClick={onInventorySearch}>
          <span>📦</span>
          库存查询
        </button>
        <button className="upload-btn-sidebar" onClick={onQuotation}>
          <span>🖼️</span>
          识别报价单
        </button>
        <button className="upload-btn-sidebar" onClick={onUpload}>
          <span>📄</span>
          上传知识文档
        </button>
      </div>
    </aside>
  )
}
