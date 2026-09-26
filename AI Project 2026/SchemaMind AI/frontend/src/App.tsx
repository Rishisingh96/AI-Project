import { useState } from 'react'
import './App.css'

function App() {
  const [count, setCount] = useState(0)

  return (
    <>
    <section className="bg-gray-800 min-h-screen flex flex-col items-center justify-center">
      <h1 className="text-3xl font-bold">Welcome to Vite + React</h1>
    </section>
    </>
  )
}

export default App
