import React, { useState } from 'react'
import { rowToQuotationItem } from '../utils/parsePriceTable'

export default function SelectablePriceTable({ headers, rows, onAddToQuotation }) {
  const [selected, setSelected] = useState(new Set())

  const toggle = (idx) => {
    setSelected(prev => {
      const next = new Set(prev)
      if (next.has(idx)) next.delete(idx)
      else next.add(idx)
      return next
    })
  }

  const toggleAll = () => {
    if (selected.size === rows.length) setSelected(new Set())
    else setSelected(new Set(rows.map((_, i) => i)))
  }

  const handleAddToQuotation = () => {
    if (selected.size === 0 || !onAddToQuotation) return
    const items = Array.from(selected).sort((a, b) => a - b).map(idx => rowToQuotationItem(rows[idx], headers, idx))
    onAddToQuotation(items)
  }

  return (
    <div className="chat-price-table-wrap">
      <div className="table-wrapper">
        <table className="chat-price-table msg-content">
          <thead>
            <tr>
              <th className="chat-price-table-check">
                <input type="checkbox" checked={rows.length > 0 && selected.size === rows.length} onChange={toggleAll} aria-label="全选" />
              </th>
              {headers.map((h, i) => (
                <th key={i}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, idx) => (
              <tr key={idx}>
                <td className="chat-price-table-check">
                  <input type="checkbox" checked={selected.has(idx)} onChange={() => toggle(idx)} />
                </td>
                {row.map((cell, j) => (
                  <td key={j}>{cell}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="chat-price-table-actions">
        <button type="button" className="chat-add-to-quotation-btn" onClick={handleAddToQuotation} disabled={selected.size === 0}>
          将选中 {selected.size} 条生成报价单（可手动修改）
        </button>
      </div>
    </div>
  )
}
