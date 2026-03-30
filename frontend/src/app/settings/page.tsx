"use client";

import React, { useState } from "react";
import {
  User,
  Mail,
  Key,
  Plug,
  Shield,
  Save,
  ExternalLink,
  CheckCircle2,
  Brain,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useToast } from "@/components/ui/toast";

export default function SettingsPage() {
  const { toast } = useToast();

  // Profile
  const [profile, setProfile] = useState({
    full_name: "Alex Morgan",
    email: "alex@outreach.com",
    company: "ColdReach AI",
  });

  // Email connections
  const [gmailConnected, setGmailConnected] = useState(true);
  const [outlookConnected, setOutlookConnected] = useState(false);

  // LLM settings
  const [llmProvider, setLlmProvider] = useState<"claude" | "openai">("claude");
  const [apiKey, setApiKey] = useState("");

  // Sending limits
  const [limits, setLimits] = useState({
    daily_limit: 200,
    hourly_limit: 30,
    warmup_enabled: true,
    warmup_increment: 5,
  });

  const handleSaveProfile = () => {
    toast({ type: "success", title: "Profile Updated", description: "Your profile has been saved." });
  };

  const handleSaveLLM = () => {
    if (!apiKey) {
      toast({ type: "error", title: "API key is required." });
      return;
    }
    toast({ type: "success", title: "LLM Settings Saved", description: `${llmProvider === "claude" ? "Claude" : "OpenAI"} configured successfully.` });
  };

  const handleSaveLimits = () => {
    toast({ type: "success", title: "Sending Limits Updated" });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-50">Settings</h1>
        <p className="mt-1 text-slate-400">
          Manage your account and platform configuration
        </p>
      </div>

      <div className="grid gap-6 xl:grid-cols-2">
        {/* Profile */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <User className="h-5 w-5 text-slate-400" />
              Profile
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <Input
              label="Full Name"
              value={profile.full_name}
              onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
            />
            <Input
              label="Email"
              type="email"
              value={profile.email}
              onChange={(e) => setProfile({ ...profile, email: e.target.value })}
            />
            <Input
              label="Company"
              value={profile.company}
              onChange={(e) => setProfile({ ...profile, company: e.target.value })}
            />
            <div className="flex justify-end pt-2">
              <Button onClick={handleSaveProfile}>
                <Save className="mr-2 h-4 w-4" /> Save Profile
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Email Connections */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Plug className="h-5 w-5 text-slate-400" />
              Email Accounts
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* Gmail */}
            <div className="flex items-center justify-between rounded-lg border border-slate-700/50 bg-slate-800/30 p-4">
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-red-500/15">
                  <Mail className="h-5 w-5 text-red-400" />
                </div>
                <div>
                  <p className="text-sm font-medium text-slate-200">Gmail</p>
                  <p className="text-xs text-slate-500">
                    {gmailConnected
                      ? "alex@outreach.com connected"
                      : "Not connected"}
                  </p>
                </div>
              </div>
              {gmailConnected ? (
                <div className="flex items-center gap-2">
                  <Badge variant="success">
                    <CheckCircle2 className="mr-1 h-3 w-3" /> Connected
                  </Badge>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="text-red-400"
                    onClick={() => {
                      setGmailConnected(false);
                      toast({ type: "info", title: "Gmail disconnected." });
                    }}
                  >
                    Disconnect
                  </Button>
                </div>
              ) : (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setGmailConnected(true);
                    toast({ type: "success", title: "Gmail connected." });
                  }}
                >
                  <ExternalLink className="mr-1.5 h-3.5 w-3.5" /> Connect
                </Button>
              )}
            </div>

            {/* Outlook */}
            <div className="flex items-center justify-between rounded-lg border border-slate-700/50 bg-slate-800/30 p-4">
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-500/15">
                  <Mail className="h-5 w-5 text-blue-400" />
                </div>
                <div>
                  <p className="text-sm font-medium text-slate-200">
                    Microsoft Outlook
                  </p>
                  <p className="text-xs text-slate-500">
                    {outlookConnected
                      ? "alex@outlook.com connected"
                      : "Not connected"}
                  </p>
                </div>
              </div>
              {outlookConnected ? (
                <div className="flex items-center gap-2">
                  <Badge variant="success">
                    <CheckCircle2 className="mr-1 h-3 w-3" /> Connected
                  </Badge>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="text-red-400"
                    onClick={() => {
                      setOutlookConnected(false);
                      toast({ type: "info", title: "Outlook disconnected." });
                    }}
                  >
                    Disconnect
                  </Button>
                </div>
              ) : (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setOutlookConnected(true);
                    toast({ type: "success", title: "Outlook connected." });
                  }}
                >
                  <ExternalLink className="mr-1.5 h-3.5 w-3.5" /> Connect
                </Button>
              )}
            </div>
          </CardContent>
        </Card>

        {/* LLM Provider */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Brain className="h-5 w-5 text-slate-400" />
              AI / LLM Provider
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="mb-1.5 block text-sm font-medium text-slate-300">
                Provider
              </label>
              <div className="grid grid-cols-2 gap-3">
                <button
                  className={`flex items-center gap-3 rounded-lg border p-4 transition-colors ${
                    llmProvider === "claude"
                      ? "border-blue-500 bg-blue-500/10"
                      : "border-slate-700 bg-slate-800/30 hover:border-slate-600"
                  }`}
                  onClick={() => setLlmProvider("claude")}
                >
                  <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-orange-500/15">
                    <Brain className="h-5 w-5 text-orange-400" />
                  </div>
                  <div className="text-left">
                    <p className="text-sm font-medium text-slate-200">
                      Anthropic Claude
                    </p>
                    <p className="text-xs text-slate-500">
                      Claude 3.5 Sonnet
                    </p>
                  </div>
                  {llmProvider === "claude" && (
                    <CheckCircle2 className="ml-auto h-5 w-5 text-blue-400" />
                  )}
                </button>
                <button
                  className={`flex items-center gap-3 rounded-lg border p-4 transition-colors ${
                    llmProvider === "openai"
                      ? "border-blue-500 bg-blue-500/10"
                      : "border-slate-700 bg-slate-800/30 hover:border-slate-600"
                  }`}
                  onClick={() => setLlmProvider("openai")}
                >
                  <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-green-500/15">
                    <Brain className="h-5 w-5 text-green-400" />
                  </div>
                  <div className="text-left">
                    <p className="text-sm font-medium text-slate-200">
                      OpenAI
                    </p>
                    <p className="text-xs text-slate-500">GPT-4o</p>
                  </div>
                  {llmProvider === "openai" && (
                    <CheckCircle2 className="ml-auto h-5 w-5 text-blue-400" />
                  )}
                </button>
              </div>
            </div>
            <div className="relative">
              <Key className="absolute left-3 top-[38px] h-4 w-4 text-slate-500" />
              <Input
                label="API Key"
                type="password"
                placeholder={
                  llmProvider === "claude"
                    ? "sk-ant-api03-..."
                    : "sk-proj-..."
                }
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                className="pl-10"
              />
            </div>
            <div className="flex justify-end pt-2">
              <Button onClick={handleSaveLLM}>
                <Save className="mr-2 h-4 w-4" /> Save LLM Settings
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Sending Limits */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Shield className="h-5 w-5 text-slate-400" />
              Sending Limits
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <Input
                label="Daily Limit"
                type="number"
                value={limits.daily_limit}
                onChange={(e) =>
                  setLimits({ ...limits, daily_limit: parseInt(e.target.value) || 0 })
                }
              />
              <Input
                label="Hourly Limit"
                type="number"
                value={limits.hourly_limit}
                onChange={(e) =>
                  setLimits({ ...limits, hourly_limit: parseInt(e.target.value) || 0 })
                }
              />
            </div>
            <div className="flex items-center justify-between rounded-lg border border-slate-700/50 bg-slate-800/30 p-4">
              <div>
                <p className="text-sm font-medium text-slate-200">
                  Email Warmup
                </p>
                <p className="text-xs text-slate-500">
                  Gradually increase sending volume for new accounts
                </p>
              </div>
              <button
                className={`relative h-6 w-11 rounded-full transition-colors ${
                  limits.warmup_enabled ? "bg-blue-600" : "bg-slate-600"
                }`}
                onClick={() =>
                  setLimits({ ...limits, warmup_enabled: !limits.warmup_enabled })
                }
              >
                <span
                  className={`absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform ${
                    limits.warmup_enabled
                      ? "translate-x-5"
                      : "translate-x-0.5"
                  }`}
                />
              </button>
            </div>
            {limits.warmup_enabled && (
              <Input
                label="Daily Increment"
                type="number"
                value={limits.warmup_increment}
                onChange={(e) =>
                  setLimits({
                    ...limits,
                    warmup_increment: parseInt(e.target.value) || 1,
                  })
                }
              />
            )}
            <div className="flex justify-end pt-2">
              <Button onClick={handleSaveLimits}>
                <Save className="mr-2 h-4 w-4" /> Save Limits
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
