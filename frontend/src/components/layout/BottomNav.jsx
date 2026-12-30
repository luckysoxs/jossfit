import { useState, useEffect } from 'react'
import { NavLink } from 'react-router-dom'
import { useUnread } from '../../contexts/UnreadContext'
import {
  LayoutDashboard,
  Dumbbell,
  Bell,
  MessageCircle,
  User,
} from 'lucide-react'

const escribiendo = () =>
  document.activeElement?.matches('input, textarea, select, [contenteditable="true"]') ?? false

export default function BottomNav() {
  const { notifications, support } = useUnread()
  const [keyboardOpen, setKeyboardOpen] = useState(false)

  useEffect(() => {
    // Detect virtual keyboard on mobile via visualViewport API
    const vv = window.visualViewport
    if (!vv) return

    // En la app instalada de iPhone el teclado encoge tambien innerHeight, asi
    // que se compara contra la altura maxima vista en esta orientacion.
    let ancho = window.innerWidth
    let alturaMaxima = window.innerHeight

    const onResize = () => {
      if (window.innerWidth !== ancho) {
        ancho = window.innerWidth
        alturaMaxima = window.innerHeight
      }
      alturaMaxima = Math.max(alturaMaxima, window.innerHeight)

      // Umbral de 150px para no confundir las barras del navegador. Si la
      // ventana misma se achico, solo cuenta como teclado al estar escribiendo.
      const tapado = window.innerHeight - vv.height > 150
      const encogida = alturaMaxima - vv.height > 150
      setKeyboardOpen(tapado || (encogida && escribiendo()))
    }

    vv.addEventListener('resize', onResize)
    return () => vv.removeEventListener('resize', onResize)
  }, [])

  const navItems = [
    { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
    { to: '/routines', icon: Dumbbell, label: 'Rutinas', tour: 'nav-rutinas' },
    { to: '/notifications', icon: Bell, label: 'Alertas', badge: notifications },
    { to: '/support', icon: MessageCircle, label: 'Ayuda', badge: support },
    { to: '/profile', icon: User, label: 'Perfil', tour: 'nav-perfil' },
  ]

  // Hide bottom nav when mobile keyboard is open
  if (keyboardOpen) return null

  return (
    <nav className="fixed bottom-0 left-0 right-0 bg-white dark:bg-gray-900 border-t border-gray-200 dark:border-gray-800 z-40 pb-safe transition-colors duration-300">
      <div className="flex justify-around items-center h-16 max-w-lg mx-auto">
        {navItems.map(({ to, icon: Icon, label, tour, badge }) => (
          <NavLink
            key={to}
            to={to}
            data-tour={tour}
            className={({ isActive }) =>
              `nav-item relative ${isActive ? 'nav-item-active' : 'nav-item-inactive'}`
            }
          >
            <div className="relative">
              <Icon size={22} />
              {badge > 0 && (
                <span className="absolute -top-1.5 -right-2.5 w-4 h-4 bg-red-500 text-white text-[9px] font-bold rounded-full flex items-center justify-center">
                  {badge > 9 ? '9+' : badge}
                </span>
              )}
            </div>
            <span>{label}</span>
          </NavLink>
        ))}
      </div>
    </nav>
  )
}
