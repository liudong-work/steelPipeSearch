import React, { useState } from 'react'
import Sidebar from './components/Sidebar'
import MessageList from './components/MessageList'
import ChatInput from './components/ChatInput'
import UploadModal from './components/UploadModal'
import QuotationModal from './components/QuotationModal'
import InventorySearchModal from './components/InventorySearchModal'
import { useChat } from './hooks/useChat'

export default function App() {
  const { conversations, activeId, messages, isLoading, newChat, setActiveId, sendMessage } = useChat()
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [uploadOpen, setUploadOpen] = useState(false)
  const [quotationOpen, setQuotationOpen] = useState(false)
  const [inventorySearchOpen, setInventorySearchOpen] = useState(false)
  const [quotationInitialItems, setQuotationInitialItems] = useState([])

  const handleSelect = (id) => {
    setActiveId(id)
    setSidebarOpen(false)
  }

  const handleQuickSend = (text) => {
    sendMessage(text)
  }

  return (
    <div className="app-layout">
      <Sidebar
        conversations={conversations}
        activeId={activeId}
        onSelect={handleSelect}
        onNewChat={() => { newChat(); setSidebarOpen(false) }}
        onUpload={() => setUploadOpen(true)}
        onQuotation={() => setQuotationOpen(true)}
        onInventorySearch={() => setInventorySearchOpen(true)}
        open={sidebarOpen}
      />

      <div
        className={`sidebar-overlay${sidebarOpen ? ' show' : ''}`}
        onClick={() => setSidebarOpen(false)}
      />

      <div className="main-area">
        <div className="main-header">
          <button className="menu-toggle" onClick={() => setSidebarOpen(o => !o)}>
            ☰
          </button>
          <span className="main-header-title">钢管搜索智能体</span>
        </div>

        <MessageList
          messages={messages}
          onQuickSend={handleQuickSend}
          onAddToQuotation={(items) => {
            setQuotationInitialItems(items)
            setQuotationOpen(true)
          }}
        />
        <ChatInput onSend={sendMessage} disabled={isLoading} />
      </div>

      <UploadModal show={uploadOpen} onClose={() => setUploadOpen(false)} />
      <InventorySearchModal
        show={inventorySearchOpen}
        onClose={() => setInventorySearchOpen(false)}
        onAddToQuotation={(items) => {
          setQuotationInitialItems(items)
          setInventorySearchOpen(false)
          setQuotationOpen(true)
        }}
      />
      <QuotationModal
        show={quotationOpen}
        onClose={() => setQuotationOpen(false)}
        initialItems={quotationInitialItems}
        onConsumeInitialItems={() => setQuotationInitialItems([])}
      />
    </div>
  )
}
