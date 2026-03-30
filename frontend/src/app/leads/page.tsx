"use client";

import React, { useState, useMemo } from "react";
import {
  Search,
  Upload,
  Plus,
  Trash2,
  Sparkles,
  X,
  FileSpreadsheet,
  ArrowRight,
  ExternalLink,
  MapPin,
  Building2,
  Briefcase,
  Mail as MailIcon,
  Phone,
  Globe,
  Tag,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge, getStatusVariant } from "@/components/ui/badge";
import { DataTable, Column } from "@/components/ui/data-table";
import { Modal } from "@/components/ui/modal";
import { useToast } from "@/components/ui/toast";
import { mockLeads } from "@/lib/mock-data";
import { Lead, LeadStatus, LeadSource } from "@/lib/types";
import { formatDate } from "@/lib/utils";

// ─── Column mapping for CSV import ────────────────────────────
const leadFields = [
  { value: "first_name", label: "First Name" },
  { value: "last_name", label: "Last Name" },
  { value: "email", label: "Email" },
  { value: "company", label: "Company" },
  { value: "title", label: "Title" },
  { value: "phone", label: "Phone" },
  { value: "linkedin_url", label: "LinkedIn URL" },
  { value: "website", label: "Website" },
  { value: "industry", label: "Industry" },
  { value: "location", label: "Location" },
  { value: "skip", label: "— Skip Column —" },
];

const statusOptions: LeadStatus[] = [
  "new",
  "contacted",
  "engaged",
  "qualified",
  "converted",
  "unsubscribed",
  "bounced",
];

const sourceOptions: LeadSource[] = [
  "csv_import",
  "manual",
  "linkedin",
  "website",
  "referral",
  "api",
];

export default function LeadsPage() {
  const { toast } = useToast();
  const [leads] = useState<Lead[]>(mockLeads);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [sourceFilter, setSourceFilter] = useState<string>("");
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());

  // Modals
  const [showAddLead, setShowAddLead] = useState(false);
  const [showImportCSV, setShowImportCSV] = useState(false);
  const [selectedLead, setSelectedLead] = useState<Lead | null>(null);

  // CSV Import state
  const [csvStep, setCsvStep] = useState<"upload" | "map">("upload");
  const [csvHeaders, setCsvHeaders] = useState<string[]>([]);
  const [csvMapping, setCsvMapping] = useState<Record<string, string>>({});
  const [csvRowCount, setCsvRowCount] = useState(0);

  // Add lead form
  const [newLead, setNewLead] = useState({
    first_name: "",
    last_name: "",
    email: "",
    company: "",
    title: "",
    phone: "",
    linkedin_url: "",
  });

  // Filtered leads
  const filteredLeads = useMemo(() => {
    return leads.filter((lead) => {
      const matchesSearch =
        !search ||
        `${lead.first_name} ${lead.last_name} ${lead.email} ${lead.company} ${lead.title}`
          .toLowerCase()
          .includes(search.toLowerCase());
      const matchesStatus = !statusFilter || lead.status === statusFilter;
      const matchesSource = !sourceFilter || lead.source === sourceFilter;
      return matchesSearch && matchesStatus && matchesSource;
    });
  }, [leads, search, statusFilter, sourceFilter]);

  const columns: Column<Lead>[] = [
    {
      key: "name",
      header: "Name",
      sortable: true,
      render: (row) => (
        <div>
          <p className="font-medium text-slate-100">
            {row.first_name} {row.last_name}
          </p>
          <p className="text-xs text-slate-500">{row.email}</p>
        </div>
      ),
    },
    {
      key: "company",
      header: "Company",
      sortable: true,
      render: (row) => (
        <div>
          <p className="text-slate-200">{row.company}</p>
          {row.industry && (
            <p className="text-xs text-slate-500">{row.industry}</p>
          )}
        </div>
      ),
    },
    {
      key: "title",
      header: "Title",
      sortable: true,
      render: (row) => <span className="text-slate-300">{row.title}</span>,
    },
    {
      key: "status",
      header: "Status",
      sortable: true,
      render: (row) => (
        <Badge variant={getStatusVariant(row.status)}>
          {row.status.charAt(0).toUpperCase() + row.status.slice(1)}
        </Badge>
      ),
    },
    {
      key: "source",
      header: "Source",
      sortable: true,
      render: (row) => (
        <span className="text-sm text-slate-400">
          {row.source.replace("_", " ")}
        </span>
      ),
    },
    {
      key: "actions",
      header: "",
      render: (row) => (
        <Button
          variant="ghost"
          size="sm"
          onClick={(e) => {
            e.stopPropagation();
            setSelectedLead(row);
          }}
        >
          View
        </Button>
      ),
      className: "w-20",
    },
  ];

  // CSV file handler
  const handleCSVUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (ev) => {
      const text = ev.target?.result as string;
      const lines = text.split("\n").filter((l) => l.trim());
      if (lines.length < 2) {
        toast({ type: "error", title: "Invalid CSV", description: "File must have a header row and at least one data row." });
        return;
      }
      const headers = lines[0].split(",").map((h) => h.trim().replace(/"/g, ""));
      setCsvHeaders(headers);
      setCsvRowCount(lines.length - 1);

      // Auto-map columns by name matching
      const autoMap: Record<string, string> = {};
      headers.forEach((h) => {
        const lower = h.toLowerCase().replace(/[^a-z]/g, "");
        const match = leadFields.find((f) =>
          f.value !== "skip" && f.value.replace("_", "").includes(lower)
        );
        if (match) autoMap[h] = match.value;
      });
      setCsvMapping(autoMap);
      setCsvStep("map");
    };
    reader.readAsText(file);
  };

  const handleImportConfirm = () => {
    toast({
      type: "success",
      title: "Import Started",
      description: `Importing ${csvRowCount} leads with mapped columns.`,
    });
    setShowImportCSV(false);
    setCsvStep("upload");
    setCsvHeaders([]);
    setCsvMapping({});
  };

  const handleAddLead = () => {
    if (!newLead.email || !newLead.first_name) {
      toast({ type: "error", title: "First name and email are required." });
      return;
    }
    toast({
      type: "success",
      title: "Lead Added",
      description: `${newLead.first_name} ${newLead.last_name} has been added.`,
    });
    setShowAddLead(false);
    setNewLead({ first_name: "", last_name: "", email: "", company: "", title: "", phone: "", linkedin_url: "" });
  };

  const handleBulkEnrich = () => {
    toast({
      type: "info",
      title: "Enrichment Started",
      description: `Enriching ${selectedIds.size} leads with AI research...`,
    });
    setSelectedIds(new Set());
  };

  const handleBulkDelete = () => {
    toast({
      type: "success",
      title: "Leads Deleted",
      description: `${selectedIds.size} leads have been removed.`,
    });
    setSelectedIds(new Set());
  };

  return (
    <div className="space-y-6">
      {/* Page header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-50">Leads</h1>
          <p className="mt-1 text-slate-400">
            Manage your contact database ({filteredLeads.length} leads)
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            onClick={() => setShowImportCSV(true)}
          >
            <Upload className="mr-2 h-4 w-4" /> Import CSV
          </Button>
          <Button onClick={() => setShowAddLead(true)}>
            <Plus className="mr-2 h-4 w-4" /> Add Lead
          </Button>
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            placeholder="Search by name, email, company..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="h-10 w-full rounded-lg border border-slate-700 bg-slate-800 pl-10 pr-4 text-sm text-slate-200 placeholder:text-slate-500 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="h-10 rounded-lg border border-slate-700 bg-slate-800 px-3 text-sm text-slate-300 focus:border-blue-500 focus:outline-none"
        >
          <option value="">All Statuses</option>
          {statusOptions.map((s) => (
            <option key={s} value={s}>
              {s.charAt(0).toUpperCase() + s.slice(1)}
            </option>
          ))}
        </select>
        <select
          value={sourceFilter}
          onChange={(e) => setSourceFilter(e.target.value)}
          className="h-10 rounded-lg border border-slate-700 bg-slate-800 px-3 text-sm text-slate-300 focus:border-blue-500 focus:outline-none"
        >
          <option value="">All Sources</option>
          {sourceOptions.map((s) => (
            <option key={s} value={s}>
              {s.replace("_", " ")}
            </option>
          ))}
        </select>
      </div>

      {/* Bulk actions */}
      {selectedIds.size > 0 && (
        <div className="flex items-center gap-3 rounded-lg border border-blue-500/30 bg-blue-500/10 px-4 py-3">
          <span className="text-sm font-medium text-blue-300">
            {selectedIds.size} lead{selectedIds.size > 1 ? "s" : ""} selected
          </span>
          <div className="ml-auto flex items-center gap-2">
            <Button variant="outline" size="sm" onClick={handleBulkEnrich}>
              <Sparkles className="mr-1.5 h-3.5 w-3.5" /> Enrich
            </Button>
            <Button variant="danger" size="sm" onClick={handleBulkDelete}>
              <Trash2 className="mr-1.5 h-3.5 w-3.5" /> Delete
            </Button>
          </div>
        </div>
      )}

      {/* Data table */}
      <DataTable
        columns={columns}
        data={filteredLeads}
        selectable
        selectedIds={selectedIds}
        onSelectionChange={setSelectedIds}
        getRowId={(row) => row.id}
        onRowClick={(row) => setSelectedLead(row)}
        emptyMessage="No leads found. Try adjusting your filters or import some leads."
      />

      {/* ─── Add Lead Modal ───────────────────────────────── */}
      <Modal
        open={showAddLead}
        onOpenChange={setShowAddLead}
        title="Add New Lead"
        description="Manually add a contact to your database."
      >
        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Input
              label="First Name"
              placeholder="John"
              value={newLead.first_name}
              onChange={(e) => setNewLead({ ...newLead, first_name: e.target.value })}
            />
            <Input
              label="Last Name"
              placeholder="Doe"
              value={newLead.last_name}
              onChange={(e) => setNewLead({ ...newLead, last_name: e.target.value })}
            />
          </div>
          <Input
            label="Email"
            type="email"
            placeholder="john@company.com"
            value={newLead.email}
            onChange={(e) => setNewLead({ ...newLead, email: e.target.value })}
          />
          <div className="grid grid-cols-2 gap-4">
            <Input
              label="Company"
              placeholder="Acme Inc"
              value={newLead.company}
              onChange={(e) => setNewLead({ ...newLead, company: e.target.value })}
            />
            <Input
              label="Title"
              placeholder="VP of Sales"
              value={newLead.title}
              onChange={(e) => setNewLead({ ...newLead, title: e.target.value })}
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Input
              label="Phone"
              placeholder="+1 555-000-0000"
              value={newLead.phone}
              onChange={(e) => setNewLead({ ...newLead, phone: e.target.value })}
            />
            <Input
              label="LinkedIn URL"
              placeholder="https://linkedin.com/in/..."
              value={newLead.linkedin_url}
              onChange={(e) => setNewLead({ ...newLead, linkedin_url: e.target.value })}
            />
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <Button variant="outline" onClick={() => setShowAddLead(false)}>
              Cancel
            </Button>
            <Button onClick={handleAddLead}>Add Lead</Button>
          </div>
        </div>
      </Modal>

      {/* ─── Import CSV Modal ────────────────────────────── */}
      <Modal
        open={showImportCSV}
        onOpenChange={(open) => {
          setShowImportCSV(open);
          if (!open) {
            setCsvStep("upload");
            setCsvHeaders([]);
            setCsvMapping({});
          }
        }}
        title="Import CSV"
        description={
          csvStep === "upload"
            ? "Upload a CSV file with your leads data."
            : `Map your CSV columns to lead fields. ${csvRowCount} rows detected.`
        }
        className="max-w-2xl"
      >
        {csvStep === "upload" ? (
          <div className="space-y-4">
            <label className="flex cursor-pointer flex-col items-center gap-3 rounded-lg border-2 border-dashed border-slate-600 p-8 transition-colors hover:border-blue-500/50 hover:bg-slate-700/30">
              <FileSpreadsheet className="h-10 w-10 text-slate-400" />
              <div className="text-center">
                <p className="text-sm font-medium text-slate-300">
                  Click to upload or drag and drop
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  CSV files up to 10MB
                </p>
              </div>
              <input
                type="file"
                accept=".csv"
                className="hidden"
                onChange={handleCSVUpload}
              />
            </label>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="max-h-80 overflow-y-auto rounded-lg border border-slate-700">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-700 bg-slate-800/80">
                    <th className="px-4 py-2 text-left text-xs font-semibold uppercase text-slate-400">
                      CSV Column
                    </th>
                    <th className="px-4 py-2 text-center text-slate-400">
                      <ArrowRight className="inline h-4 w-4" />
                    </th>
                    <th className="px-4 py-2 text-left text-xs font-semibold uppercase text-slate-400">
                      Map To
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {csvHeaders.map((header) => (
                    <tr key={header} className="border-b border-slate-700/30">
                      <td className="px-4 py-2 text-slate-300">{header}</td>
                      <td className="px-4 py-2 text-center text-slate-500">
                        <ArrowRight className="inline h-3.5 w-3.5" />
                      </td>
                      <td className="px-4 py-2">
                        <select
                          value={csvMapping[header] || "skip"}
                          onChange={(e) =>
                            setCsvMapping({ ...csvMapping, [header]: e.target.value })
                          }
                          className="h-8 w-full rounded border border-slate-600 bg-slate-700 px-2 text-sm text-slate-200 focus:border-blue-500 focus:outline-none"
                        >
                          {leadFields.map((f) => (
                            <option key={f.value} value={f.value}>
                              {f.label}
                            </option>
                          ))}
                        </select>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="flex justify-end gap-3">
              <Button
                variant="outline"
                onClick={() => {
                  setCsvStep("upload");
                  setCsvHeaders([]);
                }}
              >
                Back
              </Button>
              <Button onClick={handleImportConfirm}>
                Import {csvRowCount} Leads
              </Button>
            </div>
          </div>
        )}
      </Modal>

      {/* ─── Lead Detail Slide-over ──────────────────────── */}
      {selectedLead && (
        <div className="fixed inset-0 z-50 flex justify-end">
          <div
            className="absolute inset-0 bg-black/50 backdrop-blur-sm"
            onClick={() => setSelectedLead(null)}
          />
          <div className="relative w-full max-w-lg animate-in slide-in-from-right overflow-y-auto border-l border-slate-700 bg-slate-900 shadow-2xl">
            {/* Header */}
            <div className="sticky top-0 z-10 flex items-center justify-between border-b border-slate-700/50 bg-slate-900/90 px-6 py-4 backdrop-blur-sm">
              <h2 className="text-lg font-semibold text-slate-50">
                Lead Details
              </h2>
              <button
                onClick={() => setSelectedLead(null)}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-800 hover:text-slate-200"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="p-6 space-y-6">
              {/* Name + Status */}
              <div>
                <div className="flex items-center gap-3">
                  <div className="flex h-12 w-12 items-center justify-center rounded-full bg-gradient-to-br from-blue-500 to-purple-600 text-lg font-bold text-white">
                    {selectedLead.first_name[0]}
                    {selectedLead.last_name[0]}
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-slate-50">
                      {selectedLead.first_name} {selectedLead.last_name}
                    </h3>
                    <p className="text-sm text-slate-400">{selectedLead.title}</p>
                  </div>
                </div>
                <div className="mt-3 flex items-center gap-2">
                  <Badge variant={getStatusVariant(selectedLead.status)}>
                    {selectedLead.status.charAt(0).toUpperCase() + selectedLead.status.slice(1)}
                  </Badge>
                  {selectedLead.tags.map((tag) => (
                    <Badge key={tag} variant="default">
                      <Tag className="mr-1 h-3 w-3" />
                      {tag}
                    </Badge>
                  ))}
                </div>
              </div>

              {/* Contact info */}
              <div className="space-y-3 rounded-lg border border-slate-700/50 bg-slate-800/30 p-4">
                <h4 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
                  Contact Information
                </h4>
                <div className="space-y-2.5">
                  <InfoRow icon={MailIcon} label="Email" value={selectedLead.email} isLink />
                  {selectedLead.phone && (
                    <InfoRow icon={Phone} label="Phone" value={selectedLead.phone} />
                  )}
                  <InfoRow icon={Building2} label="Company" value={selectedLead.company} />
                  <InfoRow icon={Briefcase} label="Title" value={selectedLead.title} />
                  {selectedLead.location && (
                    <InfoRow icon={MapPin} label="Location" value={selectedLead.location} />
                  )}
                  {selectedLead.linkedin_url && (
                    <InfoRow icon={ExternalLink} label="LinkedIn" value="View Profile" isLink href={selectedLead.linkedin_url} />
                  )}
                  {selectedLead.website && (
                    <InfoRow icon={Globe} label="Website" value={selectedLead.website} isLink href={selectedLead.website} />
                  )}
                </div>
              </div>

              {/* Research summary */}
              {selectedLead.research_summary && (
                <div className="space-y-3 rounded-lg border border-slate-700/50 bg-slate-800/30 p-4">
                  <div className="flex items-center gap-2">
                    <Sparkles className="h-4 w-4 text-amber-400" />
                    <h4 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
                      AI Research Summary
                    </h4>
                  </div>
                  <p className="text-sm leading-relaxed text-slate-300">
                    {selectedLead.research_summary}
                  </p>
                </div>
              )}

              {/* Metadata */}
              <div className="space-y-2 text-sm text-slate-500">
                <p>
                  Source:{" "}
                  <span className="text-slate-400">
                    {selectedLead.source.replace("_", " ")}
                  </span>
                </p>
                <p>
                  Added: <span className="text-slate-400">{formatDate(selectedLead.created_at)}</span>
                </p>
                <p>
                  Updated: <span className="text-slate-400">{formatDate(selectedLead.updated_at)}</span>
                </p>
              </div>

              {/* Actions */}
              <div className="flex gap-3 pt-2">
                <Button className="flex-1">
                  <MailIcon className="mr-2 h-4 w-4" /> Send Email
                </Button>
                <Button variant="outline" className="flex-1">
                  <Sparkles className="mr-2 h-4 w-4" /> Enrich
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// ─── Helper sub-component ─────────────────────────────────────
function InfoRow({
  icon: Icon,
  label,
  value,
  isLink,
  href,
}: {
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  value: string;
  isLink?: boolean;
  href?: string;
}) {
  return (
    <div className="flex items-center gap-3">
      <Icon className="h-4 w-4 shrink-0 text-slate-500" />
      <span className="text-xs text-slate-500 w-16 shrink-0">{label}</span>
      {isLink ? (
        <a
          href={href || `mailto:${value}`}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-1 text-sm text-blue-400 hover:text-blue-300"
        >
          {value}
          <ExternalLink className="h-3 w-3" />
        </a>
      ) : (
        <span className="text-sm text-slate-300">{value}</span>
      )}
    </div>
  );
}
