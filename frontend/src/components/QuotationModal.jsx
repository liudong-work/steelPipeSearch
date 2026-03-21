import React, { useState, useRef, useEffect } from 'react'

export default function QuotationModal({ show, onClose, initialItems = [], onConsumeInitialItems }) {
  const [text, setText] = useState('')
  const [imageFile, setImageFile] = useState(null)
  const [dragOver, setDragOver] = useState(false)
  const [items, setItems] = useState([])
  const [source, setSource] = useState('')   // 'image' | 'text'
  const [parseMessage, setParseMessage] = useState('') // 后端提示（如识图失败说明）
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const inputRef = useRef(null)

  const setImageFromFiles = (files) => {
    const file = Array.from(files).find(f => f.type.startsWith('image/'))
    if (file) setImageFile(file)
  }

  const createEmptyRow = () => ({
    key: `row_${Date.now()}_${Math.random().toString(36).slice(2, 9)}`,
    品名: '',
    规格型号: '',
    材质: '',
    数量: '',
    数量_数值: 0,
    单价: '',
    备注: '',
  })

  const addRow = () => setItems(prev => [...prev, createEmptyRow()])

  useEffect(() => {
    if (show && initialItems && initialItems.length > 0) {
      setItems(initialItems)
      onConsumeInitialItems?.()
    }
  }, [show, initialItems])

  if (!show) return null

  const handleParse = async () => {
    if (!imageFile && !text.trim()) {
      setError('请上传图片或粘贴/输入文字')
      return
    }
    setError('')
    setLoading(true)
    const fd = new FormData()
    fd.append('text', text)
    if (imageFile) fd.append('image', imageFile)
    try {
      const res = await fetch('/api/quotation/parse', { method: 'POST', body: fd })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || '解析失败')
      setItems(Array.isArray(data.items) ? data.items : [])
      setSource(data.source || '')
      setParseMessage(data.message || '')
    } catch (err) {
      setError(err.message || '解析失败')
      setItems([])
      setSource('')
      setParseMessage('')
    } finally {
      setLoading(false)
    }
  }

  const updateItem = (key, field, value) => {
    setItems(prev => prev.map(row =>
      row.key === key ? { ...row, [field]: value } : row
    ))
  }

  const removeRow = (key) => {
    setItems(prev => prev.filter(row => row.key !== key))
  }

  const getSubtotal = (row) => {
    const q = Number(row.数量_数值) || 0
    const p = Number(row.单价) || 0
    return (q * p).toFixed(2)
  }

  const totalAmount = items.reduce((sum, row) => sum + (Number(row.数量_数值) || 0) * (Number(row.单价) || 0), 0)

  const handleExport = () => {
    const headers = ['品名', '规格型号', '材质', '数量', '单价', '小计', '备注']
    const rows = items.map(row => [
      row.品名,
      row.规格型号,
      row.材质,
      row.数量,
      row.单价 ?? '',
      getSubtotal(row),
      row.备注 ?? ''
    ])
    const csv = [headers.join(','), ...rows.map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(','))].join('\n')
    const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = `报价单_${new Date().toISOString().slice(0, 10)}.csv`
    a.click()
    URL.revokeObjectURL(a.href)
  }

  const handleClose = () => {
    setText('')
    setImageFile(null)
    setItems([])
    setSource('')
    setParseMessage('')
    setError('')
    onClose()
  }

  return (
    <div className="modal-overlay" onClick={handleClose}>
      <div className="modal quotation-modal" onClick={e => e.stopPropagation()}>
        <h3>识别报价单</h3>
        <p className="quotation-hint">支持手写、文档片段或图片，识别后自动查价并生成可编辑报价单。</p>

        <div className="quotation-inputs">
          <div className="quotation-section">
            <label>上传图片</label>
            <div
              className={`drop-zone drop-zone-sm${dragOver ? ' drag-over' : ''}`}
              onClick={() => inputRef.current?.click()}
              onDrop={e => {
                e.preventDefault()
                setDragOver(false)
                setImageFromFiles(e.dataTransfer.files)
              }}
              onDragOver={e => { e.preventDefault(); setDragOver(true) }}
              onDragLeave={() => setDragOver(false)}
            >
              {imageFile ? imageFile.name : '点击或拖拽图片到此处'}
            </div>
            <input
              ref={inputRef}
              type="file"
              accept="image/*"
              style={{ display: 'none' }}
              onChange={e => setImageFromFiles(e.target.files || [])}
            />
          </div>
          <div className="quotation-section">
            <label>或粘贴文字 / 文档内容</label>
            <textarea
              className="quotation-textarea"
              placeholder="粘贴手写识别结果、文档内容或询价列表…"
              value={text}
              onChange={e => setText(e.target.value)}
              rows={4}
            />
          </div>
        </div>

        {error && <div className="quotation-error">{error}</div>}
        {parseMessage && items.length === 0 && (
          <p className="quotation-backend-message">{parseMessage}</p>
        )}

        <div className="modal-actions">
          <button onClick={handleClose}>取消</button>
          <button
            className="btn-primary"
            onClick={() => setItems([createEmptyRow()])}
          >
            新建空白报价单
          </button>
          <button
            className="btn-primary"
            onClick={handleParse}
            disabled={loading || (!imageFile && !text.trim())}
          >
            {loading ? '识别并查价中…' : '识别并搜索'}
          </button>
        </div>

        {items.length > 0 && (
          <>
            {source === 'image' && <p className="quotation-source-hint">以下内容识别自您上传的图片</p>}
            {source === 'text' && <p className="quotation-source-hint">以下内容识别自文字</p>}
            {parseMessage && <p className="quotation-backend-message">{parseMessage}</p>}
            <div className="quotation-table-wrap">
              <table className="quotation-table">
                <thead>
                  <tr>
                    <th>品名</th>
                    <th>规格型号</th>
                    <th>材质</th>
                    <th>数量</th>
                    <th>单价</th>
                    <th>小计</th>
                    <th>备注</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {items.map(row => (
                    <tr key={row.key}>
                      <td>
                        <input
                          type="text"
                          value={row.品名}
                          onChange={e => updateItem(row.key, '品名', e.target.value)}
                          className="quotation-input"
                        />
                      </td>
                      <td>
                        <input
                          type="text"
                          value={row.规格型号}
                          onChange={e => updateItem(row.key, '规格型号', e.target.value)}
                          className="quotation-input"
                        />
                      </td>
                      <td>
                        <input
                          type="text"
                          value={row.材质}
                          onChange={e => updateItem(row.key, '材质', e.target.value)}
                          className="quotation-input"
                        />
                      </td>
                      <td>
                        <input
                          type="text"
                          value={row.数量}
                          onChange={e => {
                            const v = e.target.value
                            updateItem(row.key, '数量', v)
                            updateItem(row.key, '数量_数值', parseFloat(v) || 0)
                          }}
                          className="quotation-input"
                        />
                      </td>
                      <td>
                        <input
                          type="text"
                          value={row.单价 ?? ''}
                          onChange={e => updateItem(row.key, '单价', e.target.value)}
                          className="quotation-input"
                        />
                      </td>
                      <td className="quotation-subtotal">{getSubtotal(row)}</td>
                      <td>
                        <input
                          type="text"
                          value={row.备注 ?? ''}
                          onChange={e => updateItem(row.key, '备注', e.target.value)}
                          className="quotation-input"
                          placeholder="备注"
                        />
                      </td>
                      <td>
                        <button type="button" className="quotation-remove" onClick={() => removeRow(row.key)}>删除</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="quotation-table-actions">
              <button type="button" className="quotation-add-row" onClick={addRow}>+ 添加一行</button>
            </div>
            <div className="quotation-total">
              合计：<strong>{totalAmount.toFixed(2)}</strong> 元
            </div>
            <div className="modal-actions">
              <button onClick={handleExport}>导出 CSV 报价单</button>
              <button className="btn-primary" onClick={handleClose}>完成</button>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
