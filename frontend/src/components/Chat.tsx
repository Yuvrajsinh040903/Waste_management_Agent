import { useEffect, useMemo, useRef, useState } from "react"
import { Button } from "./ui/button"
import { Input } from "./ui/input"
import { Textarea } from "./ui/textarea"

type Message = { role: "user" | "assistant"; content: string }

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000/api"

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [loading, setLoading] = useState(false)
  const [files, setFiles] = useState<FileList | null>(null)
  const scrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" })
  }, [messages])

  const ask = async () => {
    const q = input.trim()
    if (!q) return
    setInput("")
    setMessages((m) => [...m, { role: "user", content: q }])
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: q, top_k: 5 }),
      })
      const data = await res.json()
      const answer: string = data?.answer ?? "No answer."
      setMessages((m) => [...m, { role: "assistant", content: answer }])
    } catch (e: any) {
      setMessages((m) => [...m, { role: "assistant", content: `Error: ${e?.message || "unknown"}` }])
    } finally {
      setLoading(false)
    }
  }

  const ingest = async () => {
    if (!files || files.length === 0) return
    const form = new FormData()
    Array.from(files).forEach((f) => form.append("files", f))
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/ingest/upload`, { method: "POST", body: form })
      const data = await res.json()
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          content: `Ingested ${data?.added ?? 0} chunks. Total in collection: ${data?.total_in_collection ?? 0}`,
        },
      ])
    } catch (e: any) {
      setMessages((m) => [...m, { role: "assistant", content: `Ingest error: ${e?.message || "unknown"}` }])
    } finally {
      setLoading(false)
      setFiles(null)
    }
  }

  return (
    <div className="flex h-full min-h-screen w-full flex-col">
      <header className="border-b">
        <div className="container py-4">
          <h1 className="text-xl font-semibold">RAG Chat</h1>
        </div>
      </header>
      <main className="container flex flex-1 flex-col gap-4 py-4">
        <section className="flex items-center gap-2 rounded-md border p-3">
          <Input type="file" multiple accept=".pdf" onChange={(e) => setFiles(e.target.files)} />
          <Button onClick={ingest} disabled={!files || loading}>
            Ingest PDFs
          </Button>
        </section>
        <section
          ref={scrollRef}
          className="flex-1 overflow-auto rounded-md border p-4 space-y-3 bg-secondary/30"
        >
          {messages.length === 0 && (
            <div className="text-sm text-muted-foreground">Upload PDFs and ask a question to begin.</div>
          )}
          {messages.map((m, idx) => (
            <div
              key={idx}
              className={`rounded-md p-3 ${
                m.role === "user" ? "bg-primary text-primary-foreground ml-auto max-w-[85%]" : "bg-card max-w-[85%]"
              }`}
            >
              <div className="text-xs opacity-70 mb-1">{m.role === "user" ? "You" : "Assistant"}</div>
              <div className="whitespace-pre-wrap">{m.content}</div>
            </div>
          ))}
        </section>
        <section className="flex items-center gap-2">
          <Textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a question about your PDFs..."
          />
          <Button onClick={ask} disabled={loading}>
            {loading ? "..." : "Send"}
          </Button>
        </section>
      </main>
    </div>
  )
}


