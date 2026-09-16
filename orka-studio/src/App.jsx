import React, { useState, useEffect } from 'react';
import { HomePage } from './pages/HomePage';
import { WorkflowsPage } from './pages/WorkflowsPage';
import { EnginePage } from './pages/EnginePage';
import { AgentsPage } from './pages/AgentsPage';
import { DocsPage } from './pages/DocsPage';
import { ClotraAtmosphere } from './components/ClotraAtmosphere';
import { OrkaLogo } from './components/OrkaLogo';
import { Sun, Moon } from 'lucide-react';

const DEFAULT_YAML = `version: "orka/v1alpha1"
metadata:
  id: "wf_cicd_k8s"
  name: "Production CI/CD Deploy"
policies:
  max_budget_usd: 5.00
  timeout_seconds: 600
  sandbox_required: true
tasks:
  - id: "clone_repo"
    name: "Clone Git Source"
    capability: "git_operation"
    params: { repo: "orka/service", branch: "main" }
    retry: { max_attempts: 3, backoff_seconds: 5 }
    depends_on: []
  - id: "run_tests"
    name: "Execute Pytest Suites"
    capability: "run_tests"
    params: { min_coverage: 85 }
    depends_on: ["clone_repo"]
  - id: "build_image"
    name: "Build Container Image"
    capability: "build_container"
    params: { dockerfile: "./Dockerfile" }
    depends_on: ["run_tests"]
  - id: "deploy_prod"
    name: "Rolling Deploy to Kubernetes"
    capability: "deploy_kubernetes"
    params: { cluster: "prod-us-east" }
    depends_on: ["build_image"]`;

export default function App() {
  const [theme, setTheme] = useState('dark');
  const [activePage, setActivePage] = useState(() => {
    const hash = window.location.hash.replace('#', '');
    if (['home', 'workflows', 'engine', 'agents', 'docs'].includes(hash)) {
      return hash;
    }
    return 'home';
  });

  const [goal, setGoal] = useState('Deploy microservice container to k8s cluster');
  const [executionMode, setExecutionMode] = useState('yamldsl');
  const [yamlInput, setYamlInput] = useState(DEFAULT_YAML);
  const [currentStatus, setCurrentStatus] = useState('pending');
  const [isRunning, setIsRunning] = useState(false);
  const [runDetails, setRunDetails] = useState(null);
  const [events, setEvents] = useState([]);
  const [compiledDsl, setCompiledDsl] = useState(null);
  const [yamlDsl, setYamlDsl] = useState('');
  const [simulation, setSimulation] = useState(null);
  const [agentTurns, setAgentTurns] = useState([]);

  // Theme toggle effect
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'));
  };

  // Hash change navigation listener
  useEffect(() => {
    const handleHashChange = () => {
      const hash = window.location.hash.replace('#', '');
      if (['home', 'workflows', 'engine', 'agents', 'docs'].includes(hash)) {
        setActivePage(hash);
      }
    };
    window.addEventListener('hashchange', handleHashChange);
    return () => window.removeEventListener('hashchange', handleHashChange);
  }, []);

  const navigateTo = (page) => {
    setActivePage(page);
    window.location.hash = page;
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  // Dry-Run Simulation Handler
  const handleSimulate = () => {
    setIsRunning(true);
    setCurrentStatus('compiling');
    
    setTimeout(() => {
      const runId = `sim_${Math.random().toString(36).substr(2, 9)}`;
      
      let mockDsl;
      let mockSim;
      let generatedYaml;

      if (executionMode === 'yamldsl') {
        generatedYaml = yamlInput;
        mockDsl = {
          version: 'orka/v1alpha1',
          metadata: { id: runId, name: 'Production CI/CD Deploy', description: 'Parsed from user YAML specification' },
          policies: { max_budget_usd: 5.0, timeout_seconds: 600, sandbox_required: true },
          tasks: [
            { id: 'clone_repo', name: 'Clone Git Source', capability: 'git_operation', retry: { max_attempts: 3, backoff_seconds: 5 }, depends_on: [] },
            { id: 'run_tests', name: 'Execute Pytest Suites', capability: 'run_tests', depends_on: ['clone_repo'] },
            { id: 'build_image', name: 'Build Container Image', capability: 'build_container', depends_on: ['run_tests'] },
            { id: 'deploy_prod', name: 'Rolling Deploy to Kubernetes', capability: 'deploy_kubernetes', depends_on: ['build_image'] }
          ]
        };

        mockSim = {
          estimated_duration_sec: 12.5,
          estimated_cost_usd: 0.0085,
          complexity: 'medium',
          required_gpus: 0,
          risk_score: 25,
          critical_path: ['clone_repo', 'run_tests', 'build_image', 'deploy_prod'],
          parallel_groups: [['clone_repo'], ['run_tests'], ['build_image'], ['deploy_prod']],
          failure_risks: [
            'Privileged build/deploy operations require strict sandbox isolation.',
            'Production deployment step requires network gateway reachability.'
          ],
          estimated_tokens: 350
        };
      } else {
        mockDsl = {
          version: 'orka/v1alpha1',
          metadata: { id: runId, name: `Run: ${goal.substring(0, 30)}...`, goal },
          policies: { max_budget_usd: 5.0, timeout_seconds: 600, sandbox_required: true },
          tasks: [
            { id: 'task_1', name: 'Planner Decomposition', capability: 'llm_query', depends_on: [] },
            { id: 'task_2', name: 'Code Generation', capability: 'python_code', depends_on: ['task_1'] },
            { id: 'task_3', name: 'QA Validation Gate', capability: 'run_tests', depends_on: ['task_2'] }
          ]
        };

        mockSim = {
          estimated_duration_sec: 4.8,
          estimated_cost_usd: 0.0035,
          complexity: 'low',
          required_gpus: 0,
          risk_score: 15,
          critical_path: ['task_1', 'task_2', 'task_3'],
          parallel_groups: [['task_1'], ['task_2'], ['task_3']],
          failure_risks: [],
          estimated_tokens: 1450
        };
        generatedYaml = `version: "orka/v1alpha1"\nmetadata:\n  id: "${runId}"\n  name: "Run: ${goal}"\npolicies:\n  max_budget_usd: 5.0\n  timeout_seconds: 600\n  sandbox_required: true\ntasks:\n  - id: "task_1"\n    name: "Planner Decomposition"\n    capability: "llm_query"\n    depends_on: []\n  - id: "task_2"\n    name: "Code Generation"\n    capability: "python_code"\n    depends_on: ["task_1"]\n  - id: "task_3"\n    name: "QA Validation Gate"\n    capability: "run_tests"\n    depends_on: ["task_2"]`;
      }

      setCompiledDsl(mockDsl);
      setYamlDsl(generatedYaml);
      setSimulation(mockSim);
      setCurrentStatus('pending');
      setIsRunning(false);

      const simEvt = {
        id: `evt_sim_${Date.now()}`,
        event_type: 'SimulationCompleted',
        message: `Dry-Run Simulation complete: Critical path (${mockSim.critical_path.join(' → ')}), Risk score: ${mockSim.risk_score}/100, Est. Cost: $${mockSim.estimated_cost_usd}`,
        created_at: new Date().toISOString()
      };
      setEvents((prev) => [simEvt, ...prev]);
    }, 600);
  };

  // Full Execution Handler
  const handleExecute = async () => {
    setIsRunning(true);
    setCurrentStatus('pending');
    setEvents([]);
    setRunDetails(null);
    setAgentTurns([]);

    const runId = `run_${Math.random().toString(36).substr(2, 9)}`;
    const startTime = Date.now();

    // Event 1: Init
    const event1 = {
      id: `evt_1`,
      event_type: 'WorkflowCreated',
      message: `Initialized ${executionMode === 'yamldsl' ? 'YAML DSL' : executionMode === 'multiagent' ? 'Multi-Agent Team' : 'Kernel AST'} run`,
      created_at: new Date().toISOString()
    };
    setEvents([event1]);

    // Step 1: Compiling
    setTimeout(() => {
      setCurrentStatus('compiling');
      const event2 = {
        id: `evt_2`,
        event_type: 'CompilationStarted',
        message: executionMode === 'yamldsl'
          ? 'Parsing RFC-0001 YAML, validating DAG dependencies, and running Kahn cycle detection...'
          : 'Analyzing goal intent and compiling into Orka Execution Graph (DAG)...',
        created_at: new Date().toISOString()
      };
      setEvents((prev) => [...prev, event2]);
    }, 800);

    if (executionMode === 'yamldsl') {
      // Step 2: YAML DSL Validated & Simulated
      setTimeout(() => {
        const mockDsl = {
          version: 'orka/v1alpha1',
          metadata: { id: runId, name: 'Production CI/CD Deploy' },
          policies: { max_budget_usd: 5.0, timeout_seconds: 600, sandbox_required: true },
          tasks: [
            { id: 'clone_repo', name: 'Clone Git Source', capability: 'git_operation', retry: { max_attempts: 3, backoff_seconds: 5 }, depends_on: [] },
            { id: 'run_tests', name: 'Execute Pytest Suites', capability: 'run_tests', depends_on: ['clone_repo'] },
            { id: 'build_image', name: 'Build Container Image', capability: 'build_container', depends_on: ['run_tests'] },
            { id: 'deploy_prod', name: 'Rolling Deploy to Kubernetes', capability: 'deploy_kubernetes', depends_on: ['build_image'] }
          ]
        };

        const mockSim = {
          estimated_duration_sec: 12.5,
          estimated_cost_usd: 0.0085,
          complexity: 'medium',
          required_gpus: 0,
          risk_score: 25,
          critical_path: ['clone_repo', 'run_tests', 'build_image', 'deploy_prod'],
          parallel_groups: [['clone_repo'], ['run_tests'], ['build_image'], ['deploy_prod']],
          failure_risks: [
            'Privileged build/deploy operations require strict sandbox isolation.',
            'Production deployment step requires network gateway reachability.'
          ],
          estimated_tokens: 350
        };

        setCompiledDsl(mockDsl);
        setYamlDsl(yamlInput);
        setSimulation(mockSim);
        setCurrentStatus('executing');

        const event3 = {
          id: `evt_3`,
          event_type: 'CompilationCompleted',
          message: 'YAML DSL successfully parsed and validated. 4 task nodes scheduled on DAG.',
          created_at: new Date().toISOString()
        };
        setEvents((prev) => [...prev, event3]);
      }, 1600);

      // Task 1: Clone Repo
      setTimeout(() => {
        const evtTask1 = {
          id: `evt_t1`,
          event_type: 'TaskExecuted',
          message: "Executed task node 'clone_repo' [git_operation]. Cloned orka/service (branch: main). Status: 0.",
          created_at: new Date().toISOString()
        };
        setEvents((prev) => [...prev, evtTask1]);
      }, 2600);

      // Task 2: Tests
      setTimeout(() => {
        const evtTask2 = {
          id: `evt_t2`,
          event_type: 'TaskExecuted',
          message: "Executed task node 'run_tests' [run_tests]. Ran pytest test suites. Coverage: 88.5% (Threshold: 85%). Status: 0.",
          created_at: new Date().toISOString()
        };
        setEvents((prev) => [...prev, evtTask2]);
      }, 3800);

      // Task 3: Build Container
      setTimeout(() => {
        const evtTask3 = {
          id: `evt_t3`,
          event_type: 'TaskExecuted',
          message: "Executed task node 'build_image' [build_container]. Built and tagged image 'orka/service:latest'. Status: 0.",
          created_at: new Date().toISOString()
        };
        setEvents((prev) => [...prev, evtTask3]);
      }, 5000);

      // Task 4: Deploy & Complete
      setTimeout(() => {
        const evtTask4 = {
          id: `evt_t4`,
          event_type: 'TaskExecuted',
          message: "Executed task node 'deploy_prod' [deploy_kubernetes]. Applied deployment to cluster 'prod-us-east'. Status: 0.",
          created_at: new Date().toISOString()
        };

        const duration = ((Date.now() - startTime) / 1000).toFixed(2);
        setCurrentStatus('completed');
        setIsRunning(false);

        const finalRun = {
          id: runId,
          goal: 'Production CI/CD Deploy (RFC-0001 YAML)',
          status: 'completed',
          cost_usd: 0.0085,
          duration_seconds: parseFloat(duration)
        };
        setRunDetails(finalRun);

        const eventDone = {
          id: `evt_done`,
          event_type: 'WorkflowCompleted',
          message: 'YAML Pipeline execution completed successfully. All 4 DAG nodes verified.',
          created_at: new Date().toISOString()
        };
        setEvents((prev) => [...prev, evtTask4, eventDone]);
      }, 6200);

    } else {
      // Standard Kernel or Multi-Agent Execution Flow
      setTimeout(() => {
        const mockDsl = {
          version: 'orka/v1alpha1',
          metadata: { id: runId, name: `Run: ${goal.substring(0, 25)}...`, goal },
          tasks: [
            { id: 'task_1', name: 'Planner Agent (Decomposition)', capability: 'analysis', params: { goal }, depends_on: [] },
            { id: 'task_2', name: 'Engineer Agent (Code Generation)', capability: 'python_code', params: { target: 'finance_metrics' }, depends_on: ['task_1'] },
            { id: 'task_3', name: 'QA Inspector Agent (Policy Verification)', capability: 'qa_validation', params: { min_score: 70 }, depends_on: ['task_2'] }
          ]
        };

        const mockSim = {
          estimated_duration_sec: 3.2,
          estimated_cost_usd: 0.0024,
          complexity: 'medium',
          required_gpus: 0,
          risk_score: 15,
          critical_path: ['task_1', 'task_2', 'task_3'],
          failure_risks: [],
          estimated_tokens: 1200
        };

        setCompiledDsl(mockDsl);
        setYamlDsl('');
        setSimulation(mockSim);
        setCurrentStatus('executing');

        const event3 = {
          id: `evt_3`,
          event_type: 'CompilationCompleted',
          message: `Objective compiled into Orka DSL (3 multi-agent task nodes generated). Graph validated.`,
          created_at: new Date().toISOString()
        };
        setEvents((prev) => [...prev, event3]);
      }, 1800);

      // Turn 1: Planner Turn
      setTimeout(() => {
        const plannerArtifacts = {
          subtasks: [
            { step: 1, title: 'Analyze Goal & Requirements', description: `Decomposed goal: '${goal}'` },
            { step: 2, title: 'Generate Implementation Logic', description: 'Synthesize python calculation code' },
            { step: 3, title: 'Validate Quality & Policy', description: 'Evaluate output and issue QA score' }
          ]
        };

        const turnPlanner = {
          agent_id: 'agent_planner_01',
          agent_name: 'Orka Planner Agent',
          role: 'planner',
          summary: 'Planner successfully decomposed goal into 3 execution steps.',
          artifacts: plannerArtifacts
        };

        setAgentTurns((prev) => [...prev, turnPlanner]);
        const eventPlanner = {
          id: `evt_planner`,
          event_type: 'PlannerDecomposedGoal',
          message: "Agent 'Orka Planner Agent' [planner] completed turn: Decomposed goal into 3 subtasks.",
          created_at: new Date().toISOString()
        };
        setEvents((prev) => [...prev, eventPlanner]);
      }, 2800);

      // Turn 2: Coder Turn
      setTimeout(() => {
        const pyCode = `def compute_metrics(goal_input):\n    revenue = 125000.00\n    margin = 0.35\n    profit = revenue * margin\n    return {'revenue': revenue, 'profit': profit}\n\nres = compute_metrics('${goal}')\nprint(f"Calculated Financial Metrics: Revenue=$\{res['revenue']:,.2f}, Profit=$\{res['profit']:,.2f}")`;
        const stdoutStr = "Calculated Financial Metrics: Revenue=$125,000.00, Profit=$43,750.00";

        const coderArtifacts = { generated_code: pyCode, language: 'python', stdout: stdoutStr };
        const turnCoder = {
          agent_id: 'agent_coder_01',
          agent_name: 'Orka Engineer Agent',
          role: 'coder',
          summary: 'Coder agent synthesized and executed python solution node.',
          artifacts: coderArtifacts
        };

        setAgentTurns((prev) => [...prev, turnCoder]);
        const eventCoder = {
          id: `evt_coder`,
          event_type: 'CoderGeneratedCode',
          message: "Agent 'Orka Engineer Agent' [coder] completed turn: Synthesized python code node.",
          metadata_json: JSON.stringify({ stdout: stdoutStr }),
          created_at: new Date().toISOString()
        };
        setEvents((prev) => [...prev, eventCoder]);
      }, 4000);

      // Turn 3: QA Turn & Final Completion
      setTimeout(() => {
        const qaArtifacts = {
          qa_score: 95,
          verdict: 'PASSED',
          review_notes: ['Output stdout verified non-empty.', 'No runtime errors detected.', 'Code structure validated against goal constraints.']
        };

        const turnQA = {
          agent_id: 'agent_qa_01',
          agent_name: 'Orka QA Inspector',
          role: 'qa',
          summary: 'QA Review completed: Score 95/100 [PASSED]. All checks passed.',
          artifacts: qaArtifacts
        };

        setAgentTurns((prev) => [...prev, turnQA]);
        const eventQA = {
          id: `evt_qa`,
          event_type: 'QAValidatedOutput',
          message: "Agent 'Orka QA Inspector' [qa] completed turn: QA Verdict PASSED (Score 95/100).",
          created_at: new Date().toISOString()
        };
        setEvents((prev) => [...prev, eventQA]);

        const duration = ((Date.now() - startTime) / 1000).toFixed(2);
        setCurrentStatus('completed');
        setIsRunning(false);

        const finalRun = {
          id: runId,
          goal,
          status: 'completed',
          cost_usd: 0.0024,
          duration_seconds: parseFloat(duration)
        };
        setRunDetails(finalRun);

        const eventDone = {
          id: `evt_done`,
          event_type: 'WorkflowCompleted',
          message: 'Multi-Agent Workflow completed successfully. QA Verdict: PASSED (Score: 95/100).',
          created_at: new Date().toISOString()
        };
        setEvents((prev) => [...prev, eventDone]);
      }, 5200);
    }
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', position: 'relative' }}>
      {/* Clotra Atmospheric Background (Rays, Curved Horizon, Ripples) */}
      <ClotraAtmosphere onCenterPulseClick={() => navigateTo('engine')} />

      {/* Top Navbar */}
      <header className="header-nav">
        <button 
          type="button" 
          onClick={() => navigateTo('home')} 
          style={{ background: 'transparent', border: 'none', cursor: 'pointer', padding: 0 }}
          title="Go to Home"
        >
          <OrkaLogo size={38} showWordmark={true} />
        </button>

        {/* Dynamic Multi-Page Navigation */}
        <nav className="nav-links">
          <button
            type="button"
            className={`nav-link-item ${activePage === 'home' ? 'active' : ''}`}
            onClick={() => navigateTo('home')}
          >
            Home
          </button>
          <button
            type="button"
            className={`nav-link-item ${activePage === 'workflows' ? 'active' : ''}`}
            onClick={() => navigateTo('workflows')}
          >
            Workflows
          </button>
          <button
            type="button"
            className={`nav-link-item ${activePage === 'engine' ? 'active' : ''}`}
            onClick={() => navigateTo('engine')}
          >
            Engine
          </button>
          <button
            type="button"
            className={`nav-link-item ${activePage === 'agents' ? 'active' : ''}`}
            onClick={() => navigateTo('agents')}
          >
            Agents
          </button>
          <button
            type="button"
            className={`nav-link-item ${activePage === 'docs' ? 'active' : ''}`}
            onClick={() => navigateTo('docs')}
          >
            Docs
          </button>
        </nav>

        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          {/* Theme Toggle Button */}
          <button
            type="button"
            className="theme-toggle-btn"
            onClick={toggleTheme}
            title={`Switch to ${theme === 'dark' ? 'Light' : 'Dark'} Mode`}
          >
            {theme === 'dark' ? <Sun size={15} color="#f59e0b" /> : <Moon size={15} color="#000000" />}
            <span>{theme === 'dark' ? 'Light Mode' : 'Dark Mode'}</span>
          </button>

          {/* Quick CTA button */}
          <button
            type="button"
            className="btn-clotra-nav"
            onClick={() => navigateTo('engine')}
          >
            Launch Engine
          </button>
        </div>
      </header>

      {/* Main Page Container */}
      <main className="app-container">
        {activePage === 'home' && (
          <HomePage onNavigate={navigateTo} currentStatus={currentStatus} />
        )}

        {activePage === 'workflows' && (
          <WorkflowsPage
            yamlInput={yamlInput}
            setYamlInput={setYamlInput}
            onSimulate={() => {
              setExecutionMode('yamldsl');
              handleSimulate();
            }}
            onExecute={() => {
              setExecutionMode('yamldsl');
              handleExecute();
            }}
            isRunning={isRunning}
            compiledDsl={compiledDsl}
            yamlDsl={yamlDsl}
            simulation={simulation}
            runDetails={runDetails}
            lastEvent={events.find((e) => e.event_type === 'WorkflowCompleted') || events[events.length - 1]}
          />
        )}

        {activePage === 'engine' && (
          <EnginePage
            goal={goal}
            setGoal={setGoal}
            onSimulate={() => {
              setExecutionMode('kernel');
              handleSimulate();
            }}
            onExecute={() => {
              setExecutionMode('kernel');
              handleExecute();
            }}
            isRunning={isRunning}
            currentStatus={currentStatus}
            events={events}
            runDetails={runDetails}
            lastEvent={events.find((e) => e.event_type === 'WorkflowCompleted') || events[events.length - 1]}
          />
        )}

        {activePage === 'agents' && (
          <AgentsPage
            goal={goal}
            setGoal={setGoal}
            onExecute={() => {
              setExecutionMode('multiagent');
              handleExecute();
            }}
            isRunning={isRunning}
            agentTurns={agentTurns}
            events={events}
            runDetails={runDetails}
            lastEvent={events.find((e) => e.event_type === 'QAValidatedOutput' || e.event_type === 'WorkflowCompleted') || events[events.length - 1]}
          />
        )}

        {activePage === 'docs' && (
          <DocsPage />
        )}
      </main>
    </div>
  );
}
