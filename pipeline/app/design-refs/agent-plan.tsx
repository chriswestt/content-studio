// 21st.dev "Agent Plan" by @isaiahbjork (MIT) — https://21st.dev/@isaiahbjork/components/agent-plan
// Pasted by Chris on 2026-10-22. NOTE: the copy relayed to the redesign worker was truncated (~29k chars omitted),
// so only the head is kept verbatim here. Install the full source with:
//   npx shadcn@latest add "https://21st.dev/r/isaiahbjork/agent-plan?api_key=$API_KEY_21ST"
// What Content Studio borrows: status icons per step (CheckCircle2 green = completed, CircleDotDashed blue = in-progress,
// CircleAlert yellow = need-help, CircleX red = failed, Circle grey = pending), staggered fade/slide-in of rows
// (framer-motion, ~0.2s, y: -5 -> 0), expandable subtasks with a left guide line, small status pills.
"use client";

import React, { useState } from "react";
import {
  CheckCircle2,
  Circle,
  CircleAlert,
  CircleDotDashed,
  CircleX,
} from "lucide-react";
import { motion, AnimatePresence, LayoutGroup } from "framer-motion";

interface Subtask {
  id: string;
  title: string;
  description: string;
  status: string;
  priority: string;
  tools?: string[];
}

interface Task {
  id: string;
  title: string;
  description: string;
  status: string;
  priority: string;
  level: number;
  dependencies: string[];
  subtasks: Subtask[];
}

const initialTasks: Task[] = [
  {
    id: "1",
    title: "Research Project Requirements",
    description: "Gather all necessary information about project scope and requirements",
    status: "in-progress", priority: "high", level: 0, dependencies: [],
    subtasks: [
      { id: "1.1", title: "Interview stakeholders", description: "Conduct interviews with key stakeholders to understand needs", status: "completed", priority: "high", tools: ["communication-agent", "meeting-scheduler"] },
      { id: "1.2", title: "Review existing documentation", description: "Go through all available documentation and extract requirements", status: "in-progress", priority: "medium", tools: ["file-system", "browser"] },
      { id: "1.3", title: "Compile findings report", description: "Create a comprehensive report of all gathered information", status: "need-help", priority: "medium", tools: ["file-system", "markdown-processor"] },
    ],
  },
  // ... (tasks 2-5 and the Plan component body were in Chris's paste; truncated in transit)
];
