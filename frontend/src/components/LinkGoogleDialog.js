import React, { useState } from "react";
import { toast } from "sonner";
import { api, errorMessage } from "@/lib/api";
import ConfirmDialog from "@/components/ConfirmDialog";
import GoogleSignInButton from "@/components/GoogleSignInButton";

export default function LinkGoogleDialog({ clientId, email, onClose, onLinked }) {
  const [credential, setCredential] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function link() {
    try {
      await api.post("/auth/google/link", { credential, current_password: password });
    } catch (err) {
      setError(errorMessage(err, "Could not link Google. Try again."));
      setPassword("");
      setCredential("");
      return false;
    }
    toast.success("Google linked. Sign in again to continue.");
    await onLinked();
  }

  return (
    <ConfirmDialog title="Link Google" confirmLabel="Link Google" onConfirm={link}
      description={'Choose the Google account for ' + email + '. Linking signs you out on all devices.'}
      confirmDisabled={!credential || !password} onClose={onClose}>
      {credential ? <p>Google account selected</p> :
        <GoogleSignInButton clientId={clientId} onCredential={setCredential} />}
      <label className="block my-4">Current Roster password
        <input type="password" autoComplete="current-password" className="w-full px-3 py-2"
          value={password} onChange={event => setPassword(event.target.value)} />
      </label>
      {error && <p role="alert" className="mb-4">{error}</p>}
    </ConfirmDialog>
  );
}
