"use client";

import React, { useState } from "react";
import Link from "next/link";
import {
  Plus,
  Send,
  Eye,
  MousePointerClick,
  MessageSquare,
  Calendar,
  MoreVertical,
  Play,
  Pause,
  Archive,
  Copy,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge, getStatusVariant } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { Modal } from "@/components/ui/modal";
import { Input } from "@/components/ui/input";
import { useToast } from "@/components/ui/toast";
import { mockCampaigns } from "@/lib/mock-data";
import { Campaign } from "@/lib/types";
import { formatDate, formatNumber } from "@/lib/utils";
import * as DropdownMenu from "@radix-ui/react-dropdown-menu";

export default function CampaignsPage() {
  const { toast } = useToast();
  const [campaigns] = useState<Campaign[]>(mockCampaigns);
  const [showNewCampaign, setShowNewCampaign] = useState(false);
  const [newCampaign, setNewCampaign] = useState({
    name: "",
    description: "",
    sender_email: "",
    sender_name: "",
  });

  const handleCreate = () => {
    if (!newCampaign.name) {
      toast({ type: "error", title: "Campaign name is required." });
      return;
    }
    toast({
      type: "success",
      title: "Campaign Created",
      description: `"${newCampaign.name}" has been created as a draft.`,
    });
    setShowNewCampaign(false);
    setNewCampaign({ name: "", description: "", sender_email: "", sender_name: "" });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-50">Campaigns</h1>
          <p className="mt-1 text-slate-400">
            Manage your email outreach campaigns
          </p>
        </div>
        <Button onClick={() => setShowNewCampaign(true)}>
          <Plus className="mr-2 h-4 w-4" /> New Campaign
        </Button>
      </div>

      {/* Campaign list */}
      <div className="grid gap-4">
        {campaigns.map((campaign) => (
          <CampaignCard key={campaign.id} campaign={campaign} />
        ))}
      </div>

      {/* New Campaign Modal */}
      <Modal
        open={showNewCampaign}
        onOpenChange={setShowNewCampaign}
        title="Create New Campaign"
        description="Set up the basics for your new outreach campaign."
      >
        <div className="space-y-4">
          <Input
            label="Campaign Name"
            placeholder="Q2 Enterprise Outreach"
            value={newCampaign.name}
            onChange={(e) => setNewCampaign({ ...newCampaign, name: e.target.value })}
          />
          <div>
            <label className="mb-1.5 block text-sm font-medium text-slate-300">
              Description
            </label>
            <textarea
              placeholder="Brief description of this campaign's goals..."
              value={newCampaign.description}
              onChange={(e) =>
                setNewCampaign({ ...newCampaign, description: e.target.value })
              }
              rows={3}
              className="w-full rounded-lg border border-slate-600 bg-slate-800 px-3 py-2 text-sm text-slate-100 placeholder:text-slate-500 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Input
              label="Sender Name"
              placeholder="Alex Morgan"
              value={newCampaign.sender_name}
              onChange={(e) =>
                setNewCampaign({ ...newCampaign, sender_name: e.target.value })
              }
            />
            <Input
              label="Sender Email"
              type="email"
              placeholder="alex@company.com"
              value={newCampaign.sender_email}
              onChange={(e) =>
                setNewCampaign({ ...newCampaign, sender_email: e.target.value })
              }
            />
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <Button variant="outline" onClick={() => setShowNewCampaign(false)}>
              Cancel
            </Button>
            <Button onClick={handleCreate}>Create Campaign</Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}

// ─── Campaign Card Component ────────────────────────────────
function CampaignCard({ campaign }: { campaign: Campaign }) {
  const { toast } = useToast();
  const stats = campaign.stats;

  return (
    <Card className="p-0 overflow-hidden">
      <div className="flex flex-col lg:flex-row">
        {/* Left: Info */}
        <div className="flex-1 p-5">
          <div className="flex items-start justify-between">
            <div>
              <div className="flex items-center gap-2">
                <Link
                  href={`/campaigns/${campaign.id}`}
                  className="text-lg font-semibold text-slate-50 hover:text-blue-400 transition-colors"
                >
                  {campaign.name}
                </Link>
                <Badge variant={getStatusVariant(campaign.status)}>
                  {campaign.status.charAt(0).toUpperCase() + campaign.status.slice(1)}
                </Badge>
              </div>
              {campaign.description && (
                <p className="mt-1 text-sm text-slate-400">
                  {campaign.description}
                </p>
              )}
              <div className="mt-2 flex items-center gap-4 text-xs text-slate-500">
                <span className="flex items-center gap-1">
                  <Calendar className="h-3.5 w-3.5" />
                  Created {formatDate(campaign.created_at)}
                </span>
                <span>
                  {campaign.total_leads} leads
                </span>
                <span>
                  From: {campaign.sender_name}
                </span>
              </div>
            </div>

            <DropdownMenu.Root>
              <DropdownMenu.Trigger asChild>
                <button className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-700 hover:text-slate-200">
                  <MoreVertical className="h-5 w-5" />
                </button>
              </DropdownMenu.Trigger>
              <DropdownMenu.Portal>
                <DropdownMenu.Content
                  className="z-50 min-w-[160px] rounded-lg border border-slate-700 bg-slate-800 p-1 shadow-xl"
                  sideOffset={5}
                  align="end"
                >
                  {campaign.status === "active" ? (
                    <DropdownMenu.Item
                      className="flex cursor-pointer items-center gap-2 rounded-md px-3 py-2 text-sm text-slate-300 outline-none hover:bg-slate-700"
                      onClick={() =>
                        toast({ type: "info", title: "Campaign paused." })
                      }
                    >
                      <Pause className="h-4 w-4" /> Pause
                    </DropdownMenu.Item>
                  ) : (
                    <DropdownMenu.Item
                      className="flex cursor-pointer items-center gap-2 rounded-md px-3 py-2 text-sm text-slate-300 outline-none hover:bg-slate-700"
                      onClick={() =>
                        toast({ type: "success", title: "Campaign activated." })
                      }
                    >
                      <Play className="h-4 w-4" /> Activate
                    </DropdownMenu.Item>
                  )}
                  <DropdownMenu.Item
                    className="flex cursor-pointer items-center gap-2 rounded-md px-3 py-2 text-sm text-slate-300 outline-none hover:bg-slate-700"
                    onClick={() =>
                      toast({ type: "info", title: "Campaign duplicated." })
                    }
                  >
                    <Copy className="h-4 w-4" /> Duplicate
                  </DropdownMenu.Item>
                  <DropdownMenu.Separator className="my-1 h-px bg-slate-700" />
                  <DropdownMenu.Item
                    className="flex cursor-pointer items-center gap-2 rounded-md px-3 py-2 text-sm text-red-400 outline-none hover:bg-slate-700"
                    onClick={() =>
                      toast({ type: "success", title: "Campaign archived." })
                    }
                  >
                    <Archive className="h-4 w-4" /> Archive
                  </DropdownMenu.Item>
                </DropdownMenu.Content>
              </DropdownMenu.Portal>
            </DropdownMenu.Root>
          </div>
        </div>

        {/* Right: Quick stats */}
        <div className="flex border-t border-slate-700/50 lg:border-l lg:border-t-0">
          <StatBlock icon={Send} label="Sent" value={formatNumber(stats.total_sent)} />
          <StatBlock
            icon={Eye}
            label="Opened"
            value={(stats.open_rate * 100).toFixed(1) + "%"}
          />
          <StatBlock
            icon={MousePointerClick}
            label="Clicked"
            value={(stats.click_rate * 100).toFixed(1) + "%"}
          />
          <StatBlock
            icon={MessageSquare}
            label="Replied"
            value={(stats.reply_rate * 100).toFixed(1) + "%"}
          />
        </div>
      </div>
    </Card>
  );
}

function StatBlock({
  icon: Icon,
  label,
  value,
}: {
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  value: string;
}) {
  return (
    <div className="flex flex-col items-center justify-center px-5 py-3 min-w-[90px]">
      <Icon className="mb-1 h-4 w-4 text-slate-500" />
      <span className="text-lg font-semibold text-slate-200">{value}</span>
      <span className="text-xs text-slate-500">{label}</span>
    </div>
  );
}
