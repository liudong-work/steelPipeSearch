import React, { useState, useRef } from 'react'

export default function UploadModal({ show, onClose }) {
  const [files, setFiles] = useState([])
  const [uploading, setUploading] = useState(false)
  const [dragOver, setDragOver] = useState(false)
  const inputRef = useRef(null)

  if (!show) return null

  const addFiles = (newFiles) => {
    setFiles(prev => [...prev, ...Array.from(newFiles)])
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    addFiles(e.dataTransfer.files)
  }

  const handleUpload = async () => {
    if (!files.length || uploading) return
    setUploading(true)
    const fd = new FormData()
    files.forEach(f => fd.append('files', f))
    try {
      const res = await fetch('/api/knowledge/upload', { method: 'POST', body: fd })
      const data = await res.json()
      alert(data.message)
      setFiles([])
      onClose()
    } catch (err) {
      alert('上传失败: ' + err.message)
    } finally {
      setUploading(false)
    }
  }

  const handleClose = () => {
    setFiles([])
    onClose()
  }

  return (
    <div className="modal-overlay" onClick={handleClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <h3>上传知识文档</h3>
        <div
          className={`drop-zone${dragOver ? ' drag-over' : ''}`}
          onClick={() => inputRef.current?.click()}
          onDrop={handleDrop}
          onDragOver={e => { e.preventDefault(); setDragOver(true) }}
          onDragLeave={() => setDragOver(false)}
        >
          点击或拖拽文件到此处
          <div className="hint">支持 PDF、Word、Excel、TXT 格式</div>
        </div>
        <input
          ref={inputRef}
          type="file"
          multiple
          accept=".pdf,.docx,.doc,.xlsx,.xls,.txt,.md"
          style={{ display: 'none' }}
          onChange={e => addFiles(e.target.files)}
        />
        {files.length > 0 && (
          <div className="file-list">
            {files.map((f, i) => (
              <div className="file-item" key={i}>
                <span>{f.name}</span>
                <span>{(f.size / 1024).toFixed(1)} KB</span>
              </div>
            ))}
          </div>
        )}
        <div className="modal-actions">
          <button onClick={handleClose}>取消</button>
          <button
            className="btn-primary"
            onClick={handleUpload}
            disabled={!files.length || uploading}
          >
            {uploading ? '上传中...' : '上传'}
          </button>
        </div>
      </div>
    </div>
  )
}
