'use client';

import { useState, useRef } from 'react';
import { useRouter } from 'next/navigation';

export default function Home() {
  const [topic, setTopic] = useState('');
  const [status, setStatus] = useState('');
  const [isBuilding, setIsBuilding] = useState(false);
  const router = useRouter();

  const activeSteps = useRef<Set<string>>(new Set());

  const updateStatus = (text: string) => {
    setStatus(text);
    const lowerText = text.toLowerCase();

    const newActiveSteps = new Set(activeSteps.current);

    if (lowerText.includes('research')) {
      newActiveSteps.add('step-researcher');
    } else if (lowerText.includes('academic') || lowerText.includes('paper')) {
      newActiveSteps.add('step-scholar');
    } else if (lowerText.includes('asset') || lowerText.includes('image')) {
      newActiveSteps.add('step-gatherer');
    } else if (lowerText.includes('judge') || lowerText.includes('evaluating')) {
      newActiveSteps.add('step-judge');
    } else if (lowerText.includes('writ') || lowerText.includes('build') || lowerText.includes('report')) {
      newActiveSteps.add('step-builder');
    }

    activeSteps.current = newActiveSteps;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!topic.trim()) return;

    setIsBuilding(true);
    setStatus('Initializing AI squad...');
    activeSteps.current.clear();

    const sessionId = 'session-' + Math.random().toString(36).substring(2, 15);

    try {
      const response = await fetch('http://localhost:8000/api/chat_stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          message: `Create a comprehensive research report on: ${topic}`,
          session_id: sessionId
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      if (!response.body) return;

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (!line.trim()) continue;
          try {
            const data = JSON.parse(line);
            if (data.type === 'progress') {
              updateStatus(data.text);
            } else if (data.type === 'result') {
              localStorage.setItem('currentReport', data.text);
              router.push('/report');
              return;
            }
          } catch (e) {
            console.error('Error parsing JSON:', e, line);
          }
        }
      }

    } catch (error) {
      console.error('Error:', error);
      setStatus('Something went wrong. Please refresh and try again.');
      setIsBuilding(false);
    }
  };

  return (
    <div className="container landing-page">
      <header>
        <div className="logo">🔍 Deep Researcher</div>
      </header>
      <main className="hero-section">
        <h1>Deep research on any topic.</h1>
        <p className="subtitle">
          Enter a topic, and our team of AI agents will conduct deep research, verify facts, and
          generate a comprehensive report for you.
        </p>

        {!isBuilding && (
          <form onSubmit={handleSubmit} className="hero-form">
            <input
              type="text"
              id="topic-input"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="What do you want to learn?"
              autoComplete="off"
              required
            />
            <button type="submit" id="create-button">
              <span>Start Building</span>
              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" className="w-5 h-5">
                <path fillRule="evenodd"
                  d="M3 10a.75.75 0 01.75-.75h10.638L10.23 5.29a.75.75 0 111.04-1.08l5.5 5.25a.75.75 0 010 1.08l-5.5 5.25a.75.75 0 11-1.04-1.08l4.158-3.96H3.75A.75.75 0 013 10z"
                  clipRule="evenodd" />
              </svg>
            </button>
          </form>
        )}

        {isBuilding && (
          <div className="progress-container">
            <div className="agent-status">
              <div className="status-icon">
                <div className="spinner"></div>
              </div>
              <div className="status-text">{status}</div>
            </div>
            <div className="progress-steps">
              <div className="parallel-squad-container">
                <div className="squad-label">Parallel Research Squad</div>
                <div className="parallel-squad">
                  <Step id="step-researcher" label="Researcher" icon="🔍" active={activeSteps.current.has('step-researcher')} />
                  <Step id="step-scholar" label="Scholar" icon="🎓" active={activeSteps.current.has('step-scholar')} />
                  <Step id="step-gatherer" label="Assets" icon="🖼️" active={activeSteps.current.has('step-gatherer')} />
                </div>
              </div>
              <div className="connector"></div>
              <Step id="step-judge" label="Fact-Checking" icon="⚖️" active={activeSteps.current.has('step-judge')} />
              <div className="connector"></div>
              <Step id="step-builder" label="Writing" icon="✍️" active={activeSteps.current.has('step-builder')} />
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

function Step({ id, label, icon, active }: { id: string, label: string, icon: string, active: boolean }) {
  return (
    <div className={`step ${active ? 'active' : ''}`} id={id}>
      <div className="step-icon">{icon}</div>
      <div className="step-label">{label}</div>
    </div>
  );
}
