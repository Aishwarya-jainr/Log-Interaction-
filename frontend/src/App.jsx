import LogInteractionForm from './components/LogInteractionForm';
import AIAssistantChat from './components/AIAssistantChat';

export default function App() {
  return (
    <div className="app-shell">
      {/* Top Navigation */}
      <nav className="top-nav">
        <div className="nav-brand">
          <div className="brand-icon">CRM</div>
          <span>PharmaFlow CRM</span>
          <span className="nav-badge">HCP Module</span>
        </div>
        <div className="nav-right">
          <span>Field Representative</span>
          <div className="nav-user-avatar">FR</div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="main-content">
        <div className="page-header">
          <h1 className="page-title">Log HCP Interaction</h1>
        </div>

        <div className="split-layout">
          {/* Left: Structured Form */}
          <LogInteractionForm />

          {/* Right: AI Assistant Chat */}
          <AIAssistantChat />
        </div>
      </main>
    </div>
  );
}
