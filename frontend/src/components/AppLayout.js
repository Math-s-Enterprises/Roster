import React, { useCallback, useEffect, useRef, useState } from "react";
import { readPreference, writePreference } from "@/lib/cookieConsent";
import { Outlet, NavLink, useLocation, useNavigate } from "react-router-dom";
import { Check, ChevronDown, ChevronRight, Cookie, KeyRound, LogOut, Menu, Trash2, Wand2, X } from "lucide-react";
import { ItemIndicator, RadioItem } from "@radix-ui/react-dropdown-menu";
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuRadioGroup, DropdownMenuSeparator, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";
import { useCookieSettings } from "@/components/CookieBanner";
import { useAuth } from "@/context/AuthContext";
import { api, mondayOf, ROSTER_GROUP_KEY, SHOP_CHANGED } from "@/lib/api";
import LinkGoogleDialog from "@/components/LinkGoogleDialog";
import ChangePasswordModal from "@/components/ChangePasswordModal";
import DeleteAccountModal from "@/components/DeleteAccountModal";
import RosterGroupSelect from "@/components/RosterGroupSelect";
import NotificationsDrawer from "@/components/NotificationsDrawer";
import { NotificationsProvider, useNotifications } from "@/lib/notifications";

/**
 * App shell (handoff: Sidebar).
 *
 * No icons in the nav, by design - the list is short enough to read, and
 * icons were adding noise the rest of the app does not use. Three hairline
 * bands, counts on the right where the number stays small and says
 * something, and the active item as an inset band with a green left bar.
 *
 * Counts are fetched once for the shell rather than per page, and refreshed
 * when the route changes - which is the only mutation signal available
 * without a shared cache. /rosters is asked for five records rather than its
 * default two hundred: the flag only needs the current week, and the full
 * list carries every shift of every roster.
 *
 * A zero renders as nothing rather than "0". An empty slot reads as nothing
 * to see; a zero reads as something broken.
 */

const GROUPS = [
  {
    label: "Setup",
    items: [
      { to: "/", label: "Dashboard", end: true },
      // Reachable after onboarding too: hours, roles and shift limits are the
      // settings most often got wrong first time, and there was no way back
      // to them once the wizard had been finished.
      { to: "/onboarding", label: "Shop Settings" },
      { to: "/employees", label: "Employees", countKey: "employees" },
      { to: "/calendar", label: "Holidays", countKey: "holidays" },
      { to: "/fixed-shifts", label: "Fixed Shifts", countKey: "fixedShifts" },
      { to: "/rules", label: "AI Rules", countKey: "aiRules" },
    ],
  },
  {
    label: "Scheduling",
    items: [
      { to: "/roster", label: "Roster", flagKey: "roster" },
      // No count: the archive grows without limit, so the number is noise.
      { to: "/past", label: "Past Rosters" },
    ],
  },
  {
    label: "Data",
    items: [
      { to: "/import", label: "Import Rosters" },
      { to: "/reports/hours", label: "Hours & Wages" },
      { to: "/reports/learning", label: "What It Learned" },
      { to: "/sick-report", label: "Sick Report", countKey: "sickOpen", tone: "warn" },
    ],
  },
];

const THEME_KEY = "roster_theme";

/**
 * Applied to <html> so every page, modal and portal follows - including
 * anything rendered outside this component's tree.
 */
function applyTheme(theme) {
  const root = document.documentElement;
  if (theme === "light") root.setAttribute("data-theme", "light");
  else root.removeAttribute("data-theme");
}

const today = () => new Date().toISOString().slice(0, 10);

/** Whether an absence record covers today. */
const coversToday = (record) => {
  const day = today();
  const start = record.date;
  const end = record.end_date || record.date;
  return Boolean(start) && start <= day && day <= end;
};

/**
 * The shell. Kept apart from the exported AppLayout at the foot of the file so
 * it can read the notification list, which only exists inside the provider.
 */
function Shell() {
  const { user, logout, providers } = useAuth();
  const [linkOpen, setLinkOpen] = useState(false);
  const { unread } = useNotifications();
  const [notesOpen, setNotesOpen] = useState(false);
  const [passwordOpen, setPasswordOpen] = useState(false);
  const [deleteOpen, setDeleteOpen] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [settingsOffset, setSettingsOffset] = useState(8);
  const settingsTrigger = useRef(null);
  const cookieFocusPending = useRef(false);
  const { setSidebarTrigger, openSettings: openCookieSettings } = useCookieSettings();
  useEffect(() => {
    setSidebarTrigger(settingsTrigger.current);
    return () => setSidebarTrigger(null);
  }, [setSidebarTrigger]);
  const [open, setOpen] = useState(false);
  const [counts, setCounts] = useState({});
  // Light is the default; remembering a dark choice across visits needs preferences allowed.
  const [theme, setTheme] = useState(() => readPreference(THEME_KEY) === "dark" ? "dark" : "light");
  const [rosterFlag, setRosterFlag] = useState(null);
  const [shop, setShop] = useState(null);
  const [department, setDepartment] = useState(
    () => localStorage.getItem(ROSTER_GROUP_KEY) || "",
  );
  const navigate = useNavigate();
  const { pathname, search } = useLocation();

  const loadShop = useCallback(() => {
    api.get("/shop").then(({ data }) => {
      setShop(data);
      const selected = data.current_department || data.departments?.[0] || "Shop Floor";
      setDepartment(selected);
      localStorage.setItem(ROSTER_GROUP_KEY, selected);
    }).catch(() => {});
  }, []);

  useEffect(() => { loadShop(); }, [loadShop]);

  // Shop Settings announces a save, so a roster group added there appears in
  // the switcher straight away rather than after a page refresh.
  useEffect(() => {
    window.addEventListener(SHOP_CHANGED, loadShop);
    return () => window.removeEventListener(SHOP_CHANGED, loadShop);
  }, [loadShop]);

  useEffect(() => {
    const primary = shop?.primary_department || shop?.departments?.[0];
    if (shop && department && department !== primary && pathname === "/") {
      navigate("/employees", { replace: true });
    }
  }, [shop, department, pathname, navigate]);

  const switchDepartment = (next) => {
    if (!next || next === department) return;
    localStorage.setItem(ROSTER_GROUP_KEY, next);
    const primary = shop?.primary_department || shop?.departments?.[0];
    const target = pathname === "/" && next !== primary ? "/employees" : `${pathname}${search}`;
    window.location.assign(target);
  };

  const loadCounts = useCallback(async () => {
    const [emps, holidays, fixed, rules, rosters] = await Promise.all([
      api.get("/employees").catch(() => null),
      api.get("/holidays").catch(() => null),
      api.get("/fixed-shifts").catch(() => null),
      api.get("/ai-rules").catch(() => null),
      api.get("/rosters", { params: { limit: 5 } }).catch(() => null),
    ]);

    const absences = holidays?.data || [];
    setCounts({
      employees: (emps?.data || []).filter((e) => e.is_active !== false && !e.past_staff).length,
      holidays: absences.filter((h) => h.scope === "employee" && coversToday(h)).length,
      fixedShifts: (fixed?.data || []).length,
      aiRules: (rules?.data || []).filter((r) => r.enabled !== false).length,
      sickOpen: absences.filter((h) => h.scope === "sick" && coversToday(h)).length,
    });

    if (rosters?.data) {
      const week = mondayOf();
      const current = rosters.data.find((r) => r.week_start === week);
      setRosterFlag(current ? (current.approved ? "approved" : "draft") : null);
    }
  }, []);

  useEffect(() => { loadCounts(); }, [loadCounts, pathname]);

  useEffect(() => {
    applyTheme(theme);
    writePreference(THEME_KEY, theme);
  }, [theme]);

  const signOut = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <div className="nv-shell">
      {open && <div className="nv-backdrop" onClick={() => setOpen(false)} />}

      <button
        type="button"
        data-testid="btn-menu"
        className="nv-burger"
        aria-label={open ? "Close navigation" : "Open navigation"}
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
      >
        {open ? <X size={17} /> : <Menu size={17} />}
      </button>

      <aside className="nv-side" data-open={open}>
        <div className="nv-brand">
          <span className="nv-mark" aria-hidden="true">
            <Wand2 size={17} color="var(--t-on-accent)" strokeWidth={1.7} />
          </span>
          <span style={{ minWidth: 0 }}>
            <span className="nv-brand-name" style={{ display: "block" }}>Roster</span>
            <span className="nv-brand-sub" style={{ display: "block" }}>Staff scheduling</span>
          </span>
        </div>

        <nav className="nv-nav" aria-label="Main">
          {shop?.multi_department && (
            <div className="nv-workspace">
              <span id="nv-ws-label">Roster group</span>
              {/* The shop name is already at the top of the sidebar, so the
                  options carry the group name alone. */}
              <RosterGroupSelect
                value={department}
                options={shop.departments || []}
                onChange={switchDepartment}
              />
            </div>
          )}
          {GROUPS.map((group) => ({
            ...group,
            items: group.items.filter((item) => item.label !== "Dashboard"
              || department === (shop?.primary_department || shop?.departments?.[0])),
          })).filter((group) => group.items.length > 0).map((group) => (
            <div className="nv-group" key={group.label}>
              <div className="nv-group-label">{group.label}</div>
              <ul className="nv-list">
                {group.items.map((item) => {
                  const count = item.countKey ? counts[item.countKey] : 0;
                  const flag = item.flagKey === "roster" ? rosterFlag : null;
                  return (
                    <li key={item.to}>
                      <NavLink
                        to={item.to}
                        end={item.end}
                        data-testid={`nav-${item.label.toLowerCase().replace(/\s+/g, "-")}`}
                        className="nv-item"
                        onClick={() => setOpen(false)}
                      >
                        <span>{item.label}</span>
                        {flag ? (
                          <span className="nv-flag" data-state={flag}>
                            {flag === "approved" ? "APPROVED" : "DRAFT"}
                          </span>
                        ) : count ? (
                          <span className="nv-count" data-tone={item.tone}>{count}</span>
                        ) : null}
                      </NavLink>
                    </li>
                  );
                })}
              </ul>
            </div>
          ))}
        </nav>

        {/* Between the menu and the account: it belongs to the person, not to a
            screen, and it is reachable from every screen and roster group. */}
        <div className="nt-slot">
          <button
            type="button"
            data-testid="btn-notifications"
            className="nv-item nt-trigger"
            aria-haspopup="dialog"
            onClick={() => { setNotesOpen(true); setOpen(false); }}
          >
            <span>Notifications</span>
            {unread > 0 && (
              <span className="nv-count" aria-label={`${unread} unread`}>{unread}</span>
            )}
          </button>
        </div>

        <div className="nv-account">
          <div className="nv-acc-name" title={user?.name}>{user?.name}</div>
          <div className="nv-acc-mail" title={user?.email}>{user?.email}</div>
          <DropdownMenu open={settingsOpen} onOpenChange={next => {
            if (next) {
              const trigger = settingsTrigger.current;
              // Keep account details visible beneath the menu.
              setSettingsOffset(trigger.getBoundingClientRect().top - trigger.closest(".nv-account").getBoundingClientRect().top + 8);
            }
            setSettingsOpen(next);
          }} modal={false}>
            <DropdownMenuTrigger asChild>
              <button ref={settingsTrigger} type="button" data-testid="btn-settings" className="nv-item nv-settings no-print">
                <span>Settings</span><ChevronDown size={16} aria-hidden="true" />
              </button>
            </DropdownMenuTrigger>
            <DropdownMenuContent side="top" align="start" sideOffset={settingsOffset} collisionPadding={12}
              className="nv-settings-menu no-print" aria-label="Settings"
              onCloseAutoFocus={event => {
                // Consent moves focus to its heading instead of back to the closed menu.
                if (cookieFocusPending.current) { event.preventDefault(); cookieFocusPending.current = false; }
              }}>
              <DropdownMenuLabel className="nv-settings-title">Settings</DropdownMenuLabel>
              <DropdownMenuRadioGroup aria-label="Theme" value={theme} onValueChange={setTheme}>
                <DropdownMenuLabel className="nv-settings-section">Theme</DropdownMenuLabel>
                <RadioItem value="light" data-testid="theme-light" className="nv-settings-action nv-settings-theme">
                  Light <ItemIndicator><Check aria-hidden="true" size={16} /></ItemIndicator>
                </RadioItem>
                <RadioItem value="dark" data-testid="theme-dark" className="nv-settings-action nv-settings-theme">
                  Dark <ItemIndicator><Check aria-hidden="true" size={16} /></ItemIndicator>
                </RadioItem>
              </DropdownMenuRadioGroup>
              <DropdownMenuSeparator className="nv-settings-separator" />
              <DropdownMenuItem data-testid="btn-change-password" className="nv-settings-action" onSelect={() => setPasswordOpen(true)}>
                <KeyRound aria-hidden="true" /><span>Change password</span><ChevronRight className="nv-settings-arrow" aria-hidden="true" />
              </DropdownMenuItem>
              {providers.google_client_id && user?.has_password && !user.google_linked && (
                <DropdownMenuItem data-testid="btn-link-google" className="nv-settings-action" onSelect={() => setLinkOpen(true)}>
                  <KeyRound aria-hidden="true" /><span>Link Google</span><ChevronRight className="nv-settings-arrow" aria-hidden="true" />
                </DropdownMenuItem>
              )}
              <DropdownMenuItem data-testid="btn-delete-account" className="nv-settings-action nv-settings-danger" onSelect={() => setDeleteOpen(true)}>
                <Trash2 aria-hidden="true" /><span>Delete account</span>
              </DropdownMenuItem>
              <DropdownMenuItem data-testid="btn-logout" className="nv-settings-action" onSelect={signOut}>
                <LogOut aria-hidden="true" /><span>Sign out</span>
              </DropdownMenuItem>
              <DropdownMenuSeparator className="nv-settings-separator" />
              <DropdownMenuItem data-testid="btn-cookie-settings" className="nv-settings-action" onSelect={() => {
                cookieFocusPending.current = true;
                openCookieSettings(settingsTrigger.current);
              }}>
                <Cookie aria-hidden="true" /><span>Cookie settings</span><ChevronRight className="nv-settings-arrow" aria-hidden="true" />
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
          {passwordOpen && <ChangePasswordModal onClose={() => setPasswordOpen(false)} />}
          {linkOpen && <LinkGoogleDialog clientId={providers.google_client_id} email={user.email}
            onLinked={signOut} onClose={() => setLinkOpen(false)} />}
          {deleteOpen && <DeleteAccountModal onClose={() => setDeleteOpen(false)} />}
        </div>
      </aside>

      <main className="nv-main">
        <Outlet />
      </main>

      {notesOpen && <NotificationsDrawer onClose={() => setNotesOpen(false)} />}
    </div>
  );
}

export default function AppLayout() {
  const { user } = useAuth();
  return (
    <NotificationsProvider userId={user?.user_id}>
      <Shell />
    </NotificationsProvider>
  );
}
