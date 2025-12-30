'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeKatex from 'rehype-katex';
import remarkMath from 'remark-math';
import 'katex/dist/katex.min.css';

export default function ReportPage() {
    const [report, setReport] = useState<string | null>(null);
    const [headings, setHeadings] = useState<{ id: string; text: string }[]>([]);

    useEffect(() => {
        const storedReport = localStorage.getItem('currentReport');
        if (storedReport) {
            // Strip markdown code blocks if present
            let cleanReport = storedReport;
            if (cleanReport.startsWith('```markdown')) {
                cleanReport = cleanReport.replace(/^```markdown\s*/, '').replace(/\s*```$/, '');
            } else if (cleanReport.startsWith('```')) {
                cleanReport = cleanReport.replace(/^```\s*/, '').replace(/\s*```$/, '');
            }
            setReport(cleanReport);

            // Extract h2 headings for TOC
            const lines = cleanReport.split('\n');
            const extractedHeadings = lines
                .filter(line => line.startsWith('## '))
                .map((line, index) => ({
                    id: `section-${index}`,
                    text: line.replace('## ', '').trim()
                }));
            setHeadings(extractedHeadings);
        }
    }, []);

    if (!report) {
        return (
            <div className="container">
                <div className="loading-course">Loading your report...</div>
            </div>
        );
    }

    return (
        <div className="course-page">
            <div className="course-container">
                <header className="course-header">
                    <Link href="/" className="back-link">← New Research</Link>
                    <div className="logo">🔍 Deep Researcher</div>
                </header>
                <div className="course-layout">
                    <aside className="course-sidebar">
                        <div className="toc-title">Contents</div>
                        <nav>
                            <ul className="toc-list">
                                {headings.map((heading) => (
                                    <li key={heading.id}>
                                        <a href={`#${heading.id}`} className="toc-link">
                                            {heading.text}
                                        </a>
                                    </li>
                                ))}
                            </ul>
                        </nav>
                    </aside>
                    <main className="course-main">
                        <article className="course-content">
                            <ReactMarkdown
                                remarkPlugins={[remarkGfm, remarkMath]}
                                rehypePlugins={[rehypeKatex]}
                                components={{
                                    h2: ({ node, ...props }) => {
                                        const text = props.children?.toString() || '';
                                        const id = headings.find(h => h.text === text)?.id;
                                        return <h2 id={id} {...props} />;
                                    },
                                    img: ({ node, ...props }) => (
                                        // eslint-disable-next-line @next/next/no-img-element
                                        <img {...props} style={{ maxWidth: '100%', borderRadius: '8px', margin: '24px 0' }} alt={props.alt || ''} />
                                    )
                                }}
                            >
                                {report}
                            </ReactMarkdown>
                        </article>
                    </main>
                </div>
            </div>
        </div>
    );
}
