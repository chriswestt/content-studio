# Content Studio redesign refs (from Chris, 2026-10-22)
1. agent-plan.tsx (21st.dev "Agent Plan"): animated task/subtask list with status icons (lucide CheckCircle2/CircleDotDashed/CircleAlert/CircleX/Circle) + framer-motion stagger. Use for the upload/processing progress view after drag-and-drop.
2. sidebar.tsx (21st.dev / Aceternity "Sidebar"): hover-expanding left sidebar (60px -> 300px), logo/logo-icon, links with icons, avatar at bottom, mobile slide-in menu; main dashboard area with rounded-tl-2xl panel.
Chris pasted the full source in chat; both are standard public 21st.dev components (shadcn + framer-motion + lucide-react).

Files: `agent-plan.tsx` (head only, the relayed paste was truncated; install line inside), `sidebar.tsx` (upstream Aceternity source + Chris's demo tail).
Implemented in plain HTML/CSS/JS (no React build) in `../worker/index.html` (2026-10-22 redesign).
