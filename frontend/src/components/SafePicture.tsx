/*
SafePicture.tsx

WHAT IT DOES : Catches a failure inside a picture and shows a plain message (or nothing) in its place.
WHY NEEDED   : A broken decoration must never take away the screens, their warnings or the Stop switch.
CHANGE IT    : when you want another message.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only), tested.
*/
import { Component, type ReactNode } from "react";

const MESSAGE = <p className="warnings">The picture failed to load. The list beside it shows the same information.</p>;

export class SafePicture extends Component<{ children: ReactNode; fallback?: ReactNode }, { failed: boolean }> {
  override state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  override render() {
    if (!this.state.failed) return this.props.children;
    return this.props.fallback === undefined ? MESSAGE : this.props.fallback;
  }
}
