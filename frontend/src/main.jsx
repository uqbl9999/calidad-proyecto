import React, { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './styles.css'

const groups = ['Fuertes', 'Débiles', 'Asociativas']
const pageSize = 15
const featured = ['clientes', 'productos', 'pedidos', 'devoluciones']
const fields = {
  clientes: ['customer_id', 'full_name', 'city_id', 'loyalty_tier', 'registration_date'],
  productos: ['product_id', 'product_name', 'brand', 'unit_price', 'stock_qty', 'is_active'],
  empleados: ['employee_id', 'first_name', 'last_name', 'role', 'store_id'],
  pedidos: ['order_id', 'order_date', 'customer_id', 'store_id', 'order_status', 'total_revenue'],
  detalles: ['detail_id', 'order_id', 'product_id', 'quantity', 'discount_pct', 'line_total_revenue'],
  devoluciones: ['return_id', 'order_id', 'return_reason', 'return_amount', 'return_status'],
}
const labels = {
  customer_id: 'ID de cliente', product_id: 'ID de producto', store_id: 'ID de tienda',
  employee_id: 'ID de empleado', order_id: 'ID de pedido', detail_id: 'ID de detalle',
  return_id: 'ID de devolución', return_date_id: 'ID de fecha de devolución',
  date_id: 'ID de fecha', city_id: 'ID de ciudad', district_id: 'ID de distrito',
  category_id: 'ID de categoría', subcategory_id: 'ID de subcategoría',
  full_name: 'Nombre completo', gender: 'Género', birth_date: 'Nacimiento',
  phone: 'Teléfono', email: 'Correo', loyalty_tier: 'Nivel de fidelidad',
  registration_date: 'Fecha de registro', city_name: 'Ciudad', region: 'Región',
  district_name: 'Distrito', category_name: 'Categoría', subcategory_name: 'Subcategoría',
  product_name: 'Producto', color: 'Color', size: 'Talla', brand: 'Marca',
  unit_price: 'Precio unitario', unit_cost: 'Costo unitario', stock_qty: 'Stock',
  is_active: 'Activo', store_name: 'Tienda', opening_year: 'Año de apertura',
  size_sqm: 'Superficie (m²)', store_type: 'Tipo de tienda', first_name: 'Nombre',
  last_name: 'Apellido', role: 'Cargo', hire_date: 'Fecha de ingreso',
  monthly_salary_egp: 'Salario mensual (EGP)', full_date: 'Fecha completa',
  is_ramadan: 'Ramadán', order_date: 'Fecha del pedido', payment_method: 'Método de pago',
  order_status: 'Estado del pedido', total_revenue: 'Ingreso total', total_cost: 'Costo total',
  quantity: 'Cantidad', discount_pct: 'Descuento (%)', line_total_revenue: 'Ingreso de línea',
  return_reason: 'Motivo', return_amount: 'Importe', refund_method: 'Método de reembolso',
  return_status: 'Estado de devolución',
}
const number = new Intl.NumberFormat('es-PE', { maximumFractionDigits: 6 })

async function api(url, options) {
  const response = await fetch(url, options)
  if (response.status === 204) return
  let value
  try {
    value = await response.json()
  } catch {
    throw new Error('No se pudo obtener una respuesta del servidor.')
  }
  if (!response.ok) throw new Error(value?.error || `Error HTTP ${response.status}`)
  return value
}

function display(value) {
  if (value == null) return '—'
  if (typeof value === 'boolean') return value ? 'Sí' : 'No'
  return String(value)
}

function Dashboard({ entities }) {
  const [counts, setCounts] = useState({})
  useEffect(() => {
    const controller = new AbortController()
    for (const resource of featured) {
      api(`/api/${resource}?limit=1`, { signal: controller.signal })
        .then(page => setCounts(current => ({ ...current, [resource]: page.total })))
        .catch(error => {
          if (error.name !== 'AbortError') setCounts(current => ({ ...current, [resource]: 'No disponible' }))
        })
    }
    return () => controller.abort()
  }, [])
  return <>
    <h1>Panel de datos</h1>
    <div className="metrics">
      {featured.map(resource => <a href={`#${resource}`} className="metric" key={resource}>
        <span>{entities.find(item => item.resource === resource)?.label}</span>
        <strong>{typeof counts[resource] === 'number' ? number.format(counts[resource]) : counts[resource] ?? '…'}</strong>
        <small>Ver registros →</small>
      </a>)}
    </div>
    <section className="directory">
      {groups.map(group => <article key={group}>
        <h2>Entidades {group.toLowerCase()}</h2>
        {entities.filter(item => item.group === group).map(item =>
          <a key={item.resource} href={`#${item.resource}`}>{item.label}<span aria-hidden="true">→</span></a>
        )}
      </article>)}
    </section>
  </>
}

function RecordDialog({ entity, schema, modal, close, saved }) {
  const dialog = useRef(null)
  const initial = modal.record || {}
  const [values, setValues] = useState(initial)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const deleting = modal.type === 'delete'
  const creating = modal.type === 'create'
  useEffect(() => { dialog.current.showModal() }, [])
  const entries = Object.entries(schema.properties).filter(([key]) => creating || key !== entity.pk)

  async function submit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    const route = `/api/${entity.resource}` + (creating ? '' : `/${encodeURIComponent(initial[entity.pk])}`)
    const options = { method: deleting ? 'DELETE' : creating ? 'POST' : 'PATCH' }
    if (!deleting) {
      const body = {}
      for (const [key, property] of entries) {
        const current = values[key] ?? ''
        const value = current === '' && property.nullable ? null
          : ['number', 'integer'].includes(property.type) ? Number(current)
          : property.type === 'boolean' ? current === true || current === 'true'
          : current
        if (creating || value !== initial[key]) body[key] = value
      }
      if (!creating && !Object.keys(body).length) {
        close()
        return
      }
      options.headers = { 'Content-Type': 'application/json' }
      options.body = JSON.stringify(body)
    }
    try {
      await api(route, options)
      saved(deleting ? 'Registro eliminado.' : creating ? 'Registro creado.' : 'Cambios guardados.')
    } catch (failure) {
      setError(failure.message)
      setBusy(false)
    }
  }

  return <dialog ref={dialog} aria-labelledby="dialog-title"
    onCancel={event => { event.preventDefault(); if (!busy) close() }}>
    <form onSubmit={submit}>
      <div className="dialog-heading">
        <div><p className="eyebrow">{entity.label}</p>
          <h2 id="dialog-title">{deleting ? 'Eliminar registro' : creating ? 'Nuevo registro' : 'Editar registro'}</h2>
        </div>
        <button type="button" className="close" onClick={close} disabled={busy} aria-label="Cerrar">×</button>
      </div>
      {deleting ? <p>¿Eliminar el registro <strong>{initial[entity.pk]}</strong>?</p>
        : <div className="form-grid">{entries.map(([key, property]) => {
          const required = schema.required.includes(key)
          const type = property.format === 'date' ? 'date' :
            ['number', 'integer'].includes(property.type) ? 'number' : 'text'
          const value = values[key] ?? ''
          const change = event => setValues(current => ({ ...current, [key]: event.target.value }))
          return <label key={key}>
            <span>{labels[key] || key}{required && ' *'}</span>
            {property.type === 'boolean' ?
              <select value={String(value)} required={required} onChange={change}>
                <option value="">Seleccionar</option><option value="true">Sí</option><option value="false">No</option>
              </select> :
              <input type={type} value={value} onChange={change} required={required}
                min={property.minimum} max={property.maximum}
                step={property.multipleOf || (type === 'number' ? 1 : undefined)}
                maxLength={property.maxLength}
                pattern={property.pattern ? property.pattern.replace('_.-', '_.\\-') : undefined} />}
            {property.description && <small>{property.description}</small>}
          </label>
        })}</div>}
      {error && <p className="error" role="alert">{error}</p>}
      <div className="dialog-actions">
        <button type="button" onClick={close} disabled={busy}>Cancelar</button>
        <button className={deleting ? 'danger' : 'primary'} disabled={busy}>
          {busy ? 'Procesando…' : deleting ? 'Eliminar' : 'Guardar'}
        </button>
      </div>
    </form>
  </dialog>
}

function EntityPage({ entity, schema }) {
  const [query, setQuery] = useState('')
  const [offset, setOffset] = useState(0)
  const [version, setVersion] = useState(0)
  const [page, setPage] = useState(null)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [modal, setModal] = useState(null)
  const columns = fields[entity.resource] || [entity.pk, ...Object.keys(schema.properties).filter(key => key !== entity.pk)]
  useEffect(() => {
    const controller = new AbortController()
    const params = new URLSearchParams({ q: query, offset, limit: pageSize })
    api(`/api/${entity.resource}?${params}`, { signal: controller.signal })
      .then(result => {
        if (!result.items.length && result.total && offset) {
          setOffset(Math.floor((result.total - 1) / pageSize) * pageSize)
        } else setPage(result)
      })
      .catch(failure => { if (failure.name !== 'AbortError') setError(failure.message) })
    return () => controller.abort()
  }, [entity.resource, query, offset, version])

  function navigate(nextOffset, nextQuery = query) {
    if (nextOffset === offset && nextQuery === query) return
    setPage(null)
    setError('')
    setOffset(nextOffset)
    setQuery(nextQuery)
  }

  function saved(message) {
    setModal(null)
    setNotice(message)
    setError('')
    setPage(null)
    setVersion(version + 1)
  }

  return <>
    <div className="page-heading">
      <div><p className="eyebrow">Entidades {entity.group.toLowerCase()}</p><h1>{entity.label}</h1></div>
      <button className="primary" onClick={() => setModal({ type: 'create' })}>＋ Nuevo registro</button>
    </div>
    <div className="toolbar">
      <label><span className="sr-only">Buscar en {entity.label}</span>
        <input type="search" placeholder={`Buscar en ${entity.label.toLowerCase()}…`} value={query}
          maxLength={120} onChange={event => navigate(0, event.target.value)} />
      </label>
      {page && <span>{number.format(page.total)} registros</span>}
    </div>
    {notice && <p className="notice" role="status">{notice}</p>}
    {error && <p className="error" role="alert">{error}</p>}
    {!error && !page && <p role="status">Cargando registros…</p>}
    {page && <div className="table-card">
      <div className="table-scroll" tabIndex="0" role="region" aria-label={entity.label}>
        <table>
          <thead><tr>{columns.map(key => <th key={key} scope="col">{labels[key] || key}</th>)}<th scope="col">Acciones</th></tr></thead>
          <tbody>
            {page.items.map(record => <tr key={record[entity.pk]}>
              {columns.map(key => <td key={key} className={key === entity.pk ? 'identifier' : ''}>{display(record[key])}</td>)}
              <td className="row-actions">
                <button onClick={() => setModal({ type: 'edit', record })}>Editar</button>
                <button className="delete" onClick={() => setModal({ type: 'delete', record })}>Eliminar</button>
              </td>
            </tr>)}
            {!page.items.length && <tr><td colSpan={columns.length + 1}>No se encontraron registros.</td></tr>}
          </tbody>
        </table>
      </div>
      <div className="pagination">
        <span>{page.total ? `${number.format(page.offset + 1)}–${number.format(page.offset + page.items.length)} de ${number.format(page.total)}` : '0 resultados'}</span>
        <div>
          <button disabled={!offset} onClick={() => navigate(offset - pageSize)}>Anterior</button>
          <button disabled={offset + pageSize >= page.total} onClick={() => navigate(offset + pageSize)}>Siguiente</button>
        </div>
      </div>
    </div>}
    {modal && <RecordDialog entity={entity} schema={schema} modal={modal} close={() => setModal(null)} saved={saved} />}
  </>
}

function App() {
  const [active, setActive] = useState(() => location.hash.slice(1))
  const [metadata, setMetadata] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => {
    const hashChanged = () => setActive(location.hash.slice(1))
    window.addEventListener('hashchange', hashChanged)
    Promise.all([api('/api/entidades'), api('/openapi.json')])
      .then(([entities, contract]) => setMetadata({ entities, schemas: contract.components.schemas }))
      .catch(failure => setError(failure.message))
    return () => window.removeEventListener('hashchange', hashChanged)
  }, [])
  const entity = metadata?.entities.find(item => item.resource === active)
  return <div className="shell">
    <aside>
      <a href="#" className="brand"><span className="mark" aria-hidden="true">L</span><span>Lotus Retail<small>Panel de datos</small></span></a>
      <nav aria-label="Entidades">
        <a className={!entity ? 'active' : ''} href="#" aria-current={!entity ? 'page' : undefined}>Resumen</a>
        {metadata && groups.map(group => <div className="nav-group" key={group}>
          <p>{group}</p>
          {metadata.entities.filter(item => item.group === group).map(item =>
            <a key={item.resource} href={`#${item.resource}`} className={entity === item ? 'active' : ''}
              aria-current={entity === item ? 'page' : undefined}>{item.label}</a>
          )}
        </div>)}
      </nav>
    </aside>
    <div className="workspace">
      <header><span>{entity ? `Panel / ${entity.label}` : 'Panel / Resumen'}</span><a href="/docs">Swagger UI ↗</a></header>
      <main>
        {error && <p className="error" role="alert">{error}</p>}
        {!error && !metadata && <p role="status">Cargando panel…</p>}
        {metadata && (entity ? <EntityPage key={entity.resource} entity={entity} schema={metadata.schemas[`${entity.resource}Create`]} />
          : <Dashboard entities={metadata.entities} />)}
      </main>
    </div>
  </div>
}

createRoot(document.getElementById('root')).render(<App />)
