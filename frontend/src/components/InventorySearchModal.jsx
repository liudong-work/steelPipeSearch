import React, { useState, useEffect } from 'react'

export default function InventorySearchModal({ show, onClose, onAddToQuotation }) {
  const [productName, setProductName] = useState('')
  const [material, setMaterial] = useState('')
  const [manufacturer, setManufacturer] = useState('')
  const [items, setItems] = useState([])
  const [selectedIds, setSelectedIds] = useState(new Set())
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)

  useEffect(() => {
    if (!show) {
      setItems([])
      setSelectedIds(new Set())
      setSearched(false)
    }
  }, [show])

  const handleSearch = async () => {
    setLoading(true)
    setSearched(true)
    try {
      const params = new URLSearchParams()
      if (productName.trim()) params.set('product_name', productName.trim())
      if (material.trim()) params.set('material', material.trim())
      if (manufacturer.trim()) params.set('manufacturer', manufacturer.trim())
      const res = await fetch(`/api/inventory/search?${params}`)
      const data = await res.json()
      setItems(Array.isArray(data.items) ? data.items : [])
      setSelectedIds(new Set())
    } catch (e) {
      setItems([])
    } finally {
      setLoading(false)
    }
  }

  const toggleSelect = (id) => {
    setSelectedIds(prev => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  }

  const toggleSelectAll = () => {
    if (selectedIds.size === items.length) setSelectedIds(new Set())
    else setSelectedIds(new Set(items.map(r => r.id)))
  }

  const handleAddToQuotation = async () => {
    if (selectedIds.size === 0) return
    setLoading(true)
    try {
      const res = await fetch('/api/quotation/from-inventory', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ inventory_ids: Array.from(selectedIds) }),
      })
      const data = await res.json()
      const list = Array.isArray(data.items) ? data.items : []
      if (list.length) {
        onAddToQuotation(list)
        onClose()
      }
    } finally {
      setLoading(false)
    }
  }

  if (!show) return null

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal inventory-search-modal" onClick={e => e.stopPropagation()}>
        <h3>库存查询</h3>
        <p className="inventory-search-hint">按条件查询库存，勾选若干条后可生成报价单。</p>

        <div className="inventory-search-form">
          <input
            type="text"
            placeholder="品名（如无缝钢管、焊管）"
            value={productName}
            onChange={e => setProductName(e.target.value)}
            className="inventory-search-input"
          />
          <input
            type="text"
            placeholder="材质（如20#、Q235B）"
            value={material}
            onChange={e => setMaterial(e.target.value)}
            className="inventory-search-input"
          />
          <input
            type="text"
            placeholder="钢厂/品牌"
            value={manufacturer}
            onChange={e => setManufacturer(e.target.value)}
            className="inventory-search-input"
          />
          <button type="button" className="btn-primary" onClick={handleSearch} disabled={loading}>
            {loading ? '查询中…' : '查询'}
          </button>
        </div>

        {searched && (
          <>
            <div className="inventory-table-wrap">
              {items.length === 0 ? (
                <p className="inventory-search-empty">未查到匹配库存</p>
              ) : (
                <table className="inventory-table">
                  <thead>
                    <tr>
                      <th>
                        <input
                          type="checkbox"
                          checked={items.length > 0 && selectedIds.size === items.length}
                          onChange={toggleSelectAll}
                        />
                      </th>
                      <th>品名</th>
                      <th>规格型号</th>
                      <th>材质</th>
                      <th>钢厂/品牌</th>
                      <th>数量(支)</th>
                      <th>重量(吨)</th>
                      <th>仓库</th>
                    </tr>
                  </thead>
                  <tbody>
                    {items.map(row => (
                      <tr key={row.id}>
                        <td>
                          <input
                            type="checkbox"
                            checked={selectedIds.has(row.id)}
                            onChange={() => toggleSelect(row.id)}
                          />
                        </td>
                        <td>{row.品名}</td>
                        <td>{row.规格型号}</td>
                        <td>{row.材质}</td>
                        <td>{row['钢厂/品牌']}</td>
                        <td>{row['数量(支)']}</td>
                        <td>{row['重量(吨)']}</td>
                        <td>{row.仓库}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
            {items.length > 0 && (
              <div className="modal-actions">
                <button onClick={onClose}>取消</button>
                <button
                  className="btn-primary"
                  onClick={handleAddToQuotation}
                  disabled={selectedIds.size === 0 || loading}
                >
                  将选中 {selectedIds.size} 条加入报价单
                </button>
              </div>
            )}
          </>
        )}

        <div className="modal-actions" style={{ marginTop: 12 }}>
          <button onClick={onClose}>关闭</button>
        </div>
      </div>
    </div>
  )
}
