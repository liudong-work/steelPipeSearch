/** 规范单行或 || 分隔的报价表为多行 markdown */
function ensurePipeWrapped(line) {
  const s = line.trim()
  if (!s) return ''
  if (s.startsWith('|') && s.endsWith('|')) return s
  if (s.startsWith('|')) return s + '|'
  if (s.endsWith('|')) return '|' + s
  return '| ' + s + ' |'
}

function makeSeparator(n) {
  return '|' + Array(n).fill('---').join('|') + '|'
}

function normalizeSingleLineTable(line) {
  const cells = line.split(/\s*\|\s*/).map(s => s.trim()).filter(Boolean)
  const colCount = 7
  if (cells.length < colCount || cells.length % colCount !== 0) return line
  const rows = []
  for (let i = 0; i < cells.length; i += colCount) {
    rows.push('| ' + cells.slice(i, i + colCount).join(' | ') + ' |')
  }
  return [rows[0], makeSeparator(colCount), ...rows.slice(1)].join('\n')
}

export function normalizePriceTableInContent(content) {
  if (!content || typeof content !== 'string') return content
  const text = content.trim()
  if (!text.includes('品名') || (!text.includes('单价') && !text.includes('价格'))) return content
  const lines = text.split('\n')
  const out = []
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i]
    const t = line.trim()
    if (!t) { out.push(line); continue }
    if (t.includes('||')) {
      const parts = t.split(/\s*\|\|\s*/).map(s => s.trim()).filter(Boolean)
      if (parts.length >= 2 && parts[0].includes('品名') && (parts[0].includes('单价') || parts[0].includes('价格'))) {
        const rowLines = parts.map(p => ensurePipeWrapped(p))
        const colCount = Math.max(2, (rowLines[0].match(/\|/g) || []).length - 1)
        out.push([rowLines[0], makeSeparator(colCount), ...rowLines.slice(1)].join('\n'))
        continue
      }
    }
    if ((t.match(/\|/g) || []).length >= 6 && t.includes('品名') && (t.includes('单价') || t.includes('价格'))) {
      out.push(normalizeSingleLineTable(t))
      continue
    }
    out.push(line)
  }
  return out.join('\n')
}

function parseTableCell(line) {
  const s = line.trim()
  if (!s.startsWith('|')) return null
  return s.slice(1).split('|').map(p => p.trim()).filter(Boolean)
}

function isPriceTableHeader(headers) {
  const t = headers.join(' ')
  return t.includes('品名') && (t.includes('单价') || t.includes('价格'))
}

/** 匹配 markdown 表格分隔行：|---|---|...| 或 |:---|---:| */
function isTableSeparatorLine(line) {
  const t = line.trim()
  if (!t.startsWith('|') || !t.endsWith('|')) return false
  const inner = t.slice(1, -1)
  return /^[\s\-:|]+$/.test(inner)
}

export function parseContentWithPriceTables(content) {
  const normalized = normalizePriceTableInContent(content || '')
  if (!normalized) return [{ type: 'md', content: '' }]
  const segments = []
  const lines = normalized.split(/\r?\n/)
  let i = 0
  let mdBuffer = []

  while (i < lines.length) {
    const line = lines[i]
    const trimmed = line.trim()
    if (!trimmed.startsWith('|') || !trimmed.endsWith('|') || trimmed.length < 4) {
      mdBuffer.push(line)
      i++
      continue
    }
    const headerCells = parseTableCell(line)
    if (!headerCells || headerCells.length < 2) {
      mdBuffer.push(line)
      i++
      continue
    }
    const tableStart = i
    i++
    if (i >= lines.length) {
      mdBuffer.push(line)
      continue
    }
    const sepLine = lines[i]
    if (!isTableSeparatorLine(sepLine)) {
      mdBuffer.push(line)
      i++
      continue
    }
    i++
    const rows = []
    while (i < lines.length && lines[i].trim().startsWith('|')) {
      const currentLine = lines[i]
      if (isTableSeparatorLine(currentLine)) {
        i++
        continue
      }
      const cells = parseTableCell(currentLine)
      if (cells && cells.length === headerCells.length) rows.push(cells)
      i++
    }
    if (rows.length > 0 && isPriceTableHeader(headerCells)) {
      if (mdBuffer.length) {
        segments.push({ type: 'md', content: mdBuffer.join('\n') })
        mdBuffer = []
      }
      segments.push({ type: 'priceTable', headers: headerCells, rows })
    } else {
      for (let k = tableStart; k < i; k++) mdBuffer.push(lines[k])
    }
  }
  if (mdBuffer.length) segments.push({ type: 'md', content: mdBuffer.join('\n') })
  return segments
}

function headerToField(header) {
  const h = (header || '').trim()
  if (h.includes('品名')) return '品名'
  if (h.includes('规格')) return '规格型号'
  if (h.includes('材质')) return '材质'
  if (h.includes('单价') || h.includes('价格')) return '单价'
  if (h.includes('备注')) return '备注'
  return null
}

export function rowToQuotationItem(rowCells, headers, rowIndex) {
  const get = (field) => {
    const idx = headers.findIndex(h => headerToField(h) === field)
    if (idx >= 0 && rowCells[idx] !== undefined) return String(rowCells[idx]).trim()
    return ''
  }
  const 单价Str = get('单价')
  return {
    key: `chat_${rowIndex}_${Date.now()}`,
    品名: get('品名') || '无缝钢管',
    规格型号: get('规格型号'),
    材质: get('材质'),
    数量: '1',
    数量_数值: 1,
    单价: 单价Str ? parseFloat(单价Str.replace(/[^\d.]/g, '')) || null : null,
    备注: get('备注'),
  }
}
