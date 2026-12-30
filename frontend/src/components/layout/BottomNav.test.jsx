import { act, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import BottomNav from './BottomNav'

vi.mock('../../contexts/UnreadContext', () => ({
  useUnread: () => ({ notifications: 0, support: 0 }),
}))

// jsdom no trae visualViewport: uno minimo con la altura que se le ponga.
let vv
const original = { width: window.innerWidth, height: window.innerHeight }

function pantalla({ ventana, visible, ancho = 440 }) {
  window.innerHeight = ventana
  window.innerWidth = ancho
  vv.height = visible
  act(() => { vv.dispatchEvent(new Event('resize')) })
}

function montar() {
  render(
    <MemoryRouter>
      <input aria-label="reps" />
      <BottomNav />
    </MemoryRouter>
  )
}

const barra = () => screen.queryByRole('navigation')
const enfocar = () => act(() => screen.getByLabelText('reps').focus())

beforeEach(() => {
  vv = new EventTarget()
  vv.height = 956
  window.visualViewport = vv
  window.innerHeight = 956
  window.innerWidth = 440
})

afterEach(() => {
  delete window.visualViewport
  window.innerWidth = original.width
  window.innerHeight = original.height
})

describe('BottomNav y el teclado', () => {
  it('se esconde cuando el teclado solo encoge la parte visible', () => {
    montar()
    enfocar()
    pantalla({ ventana: 956, visible: 567 })
    expect(barra()).toBeNull()
  })

  it('se esconde cuando el teclado encoge tambien la ventana (iPhone, app instalada)', () => {
    montar()
    enfocar()
    pantalla({ ventana: 567, visible: 567 })
    expect(barra()).toBeNull()
  })

  it('vuelve al cerrar el teclado', () => {
    montar()
    enfocar()
    pantalla({ ventana: 567, visible: 567 })
    pantalla({ ventana: 956, visible: 956 })
    expect(barra()).toBeInTheDocument()
  })

  it('no desaparece si la ventana se achica sin estar escribiendo', () => {
    montar()
    pantalla({ ventana: 500, visible: 500 })
    expect(barra()).toBeInTheDocument()
  })

  it('no confunde girar el telefono con el teclado', () => {
    montar()
    enfocar()
    pantalla({ ventana: 440, visible: 440, ancho: 956 })
    expect(barra()).toBeInTheDocument()
  })
})
