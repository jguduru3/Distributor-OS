import { Component, type ErrorInfo, type ReactNode } from "react";

/** Catches render errors anywhere below it, so one broken screen shows a way out instead of a blank page. */
export class ErrorBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };

  static getDerivedStateFromError() { return { failed: true }; }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("Screen failed to render", error, info.componentStack);
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <div role="alert" style={{ maxWidth: 420, margin: "15vh auto", padding: 24, textAlign: "center" }}>
        <h1 style={{ fontSize: 22, marginBottom: 8 }}>Something went wrong on this screen</h1>
        <p style={{ marginBottom: 16 }}>Your data is safe. Reload to continue; if it happens again, tell your administrator what you were doing.</p>
        <button type="button" className="btn pri" onClick={() => { window.location.href = "/"; }}>Reload</button>
      </div>
    );
  }
}
