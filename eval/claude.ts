// Runs Claude headless through the Claude Code CLI, with nothing of this computer's setup in the context.
import { spawn } from 'node:child_process'
import { mkdtempSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

export interface Answer { text: string; cost: number; seconds: number; output: number }

export function claude(model: string, system: string, prompt: string): Promise<Answer> {
  const dir = mkdtempSync(join(tmpdir(), 'tie-'))
  writeFileSync(join(dir, 's.txt'), system)
  const env: Record<string, string> = { CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC: '1' }
  for (const [k, v] of Object.entries(process.env)) if (v && !/^(CLAUDE|ANTHROPIC|AWS)/.test(k)) env[k] = v
  const started = Date.now()
  return new Promise((resolve, reject) => {
    const p = spawn('claude', ['-p', '--model', model, '--system-prompt-file', join(dir, 's.txt'), '--output-format', 'json', '--max-turns', '1', '--tools', '', '--strict-mcp-config', '--setting-sources', '', '--no-session-persistence'], { cwd: dir, env })
    let out = '', err = ''
    p.stdout.on('data', (d) => (out += d))
    p.stderr.on('data', (d) => (err += d))
    const timer = setTimeout(() => p.kill(), 600_000)
    p.on('close', () => {
      clearTimeout(timer)
      try {
        const r = JSON.parse(out)
        if (r.is_error) return reject(new Error(String(r.result).slice(0, 300)))
        resolve({ text: r.result, cost: r.total_cost_usd, seconds: (Date.now() - started) / 1000, output: r.usage?.output_tokens })
      } catch { reject(new Error(`no answer: ${err.slice(0, 200)} ${out.slice(0, 200)}`)) }
    })
    p.stdin.end(prompt)
  })
}
