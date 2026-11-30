/**
 * Vayal Kural - Google Sheet helper script.
 * Paste this whole file into the Sheet: Extensions > Apps Script.
 * It lets the Vayal Kural server read the tabs and add rows, and it
 * emails the agriculture officer whenever a farmer asks for a callback.
 *
 * Settings (Apps Script > Project Settings > Script properties):
 *   VAYAL_SECRET   - the same secret phrase you put in Vercel and ElevenLabs
 *                    (easiest: Sheet menu Vayal Kural > Set secret password)
 *   OFFICER_EMAIL  - who gets the callback emails (comma-separate several)
 */

var TABS = {
  Advisories: ["id","crop","problem_en","problem_ta","symptoms_ta","keywords","advice_ta","dose_exact",
               "dose_spoken_ta","dose_per_10L_tank","safety_ta","source_url","officer_notes","approved",
               "approved_by","approved_on"],
  Deadlines: ["id","scheme_en","scheme_ta","crop","district","last_date","details_ta","source_url","approved"],
  Prices_Manual: ["date","market","commodity","variety","unit","min_price","max_price","modal_price","entered_by"],
  Farmers: ["phone","name","village","district","crops","joined_on","notes"],
  Calls: ["timestamp","conversation_id","farmer_phone","farmer_name","district","is_repeat_caller","topic","crop",
          "problem_id","advice_given","market","commodity","price_told","agent_unsure","escalated","helped",
          "farmer_comment"],
  Callbacks: ["timestamp","conversation_id","name","phone","village","district","crop","problem","reason",
              "status","officer_notes"],
  Followups: ["date","farmer_phone","conversation_id","followed_advice","trusts_vayal_kural_1to5",
              "crop_loss_avoided_rs","price_realised_rs_per_unit","input_cost_saved_rs","notes","entered_by"]
};
var WRITABLE = { Calls: true, Callbacks: true };

function onOpen() {
  SpreadsheetApp.getUi().createMenu("Vayal Kural")
    .addItem("Create missing tabs", "createTabs")
    .addItem("Load starter data (only into empty tabs)", "loadStarterData")
    .addItem("Set secret password", "setSecret")
    .addItem("Set officer email", "setOfficerEmail")
    .addItem("Send test email to officer", "testEmail")
    .addToUi();
}

var DEFAULT_OFFICER_EMAIL = "smsventures17@gmail.com";

/** One-time setup, can be run from the Apps Script editor (Run > setup). */
function setup() {
  var props = PropertiesService.getScriptProperties();
  if (!props.getProperty("OFFICER_EMAIL")) props.setProperty("OFFICER_EMAIL", DEFAULT_OFFICER_EMAIL);
  var loaded = loadStarterRows_();
  Logger.log("Setup done. Starter data: " + (loaded.join(", ") || "tabs already had data"));
}

function setSecret() {
  var ui = SpreadsheetApp.getUi();
  var r = ui.prompt("Vayal Kural secret password",
    "Type the same secret password you put in Vercel (VAYAL_SECRET) and ElevenLabs (vayal_secret):",
    ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK || !r.getResponseText().trim()) return;
  PropertiesService.getScriptProperties().setProperty("VAYAL_SECRET", r.getResponseText().trim());
  ui.alert("Secret password saved.");
}

function setOfficerEmail() {
  var ui = SpreadsheetApp.getUi();
  var cur = PropertiesService.getScriptProperties().getProperty("OFFICER_EMAIL") || "";
  var r = ui.prompt("Officer email", "Who gets callback emails? (now: " + cur + ")", ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK || !r.getResponseText().trim()) return;
  PropertiesService.getScriptProperties().setProperty("OFFICER_EMAIL", r.getResponseText().trim());
  ui.alert("Officer email saved.");
}

var STARTER_URL = "https://raw.githubusercontent.com/SRAENCREATIONS/vayal-kural/main/sheet/starter_tabs/";

/** Fills Advisories and Deadlines from the project's starter files, but only
 *  when a tab has nothing below its header, so officer edits are never overwritten. */
function loadStarterData() {
  var loaded = loadStarterRows_();
  SpreadsheetApp.getUi().alert(loaded.length ? "Loaded: " + loaded.join(", ") : "Nothing loaded: the tabs already have data.");
}

function loadStarterRows_() {
  createTabs();
  var ss = SpreadsheetApp.getActive();
  var loaded = [];
  ["Advisories", "Deadlines"].forEach(function (name) {
    var sh = ss.getSheetByName(name);
    if (sh.getLastRow() > 1) return;
    var text = UrlFetchApp.fetch(STARTER_URL + name + ".csv").getContentText("UTF-8").replace(/^﻿/, "");
    var rows = Utilities.parseCsv(text);
    if (rows.length < 2) return;
    var head = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0].map(String);
    var idx = head.map(function (h) { return rows[0].indexOf(h); });
    var out = rows.slice(1).map(function (r) { return idx.map(function (i) { return i < 0 ? "" : r[i]; }); });
    sh.getRange(2, 1, out.length, head.length).setValues(out);
    loaded.push(name + " (" + out.length + " rows)");
  });
  return loaded;
}

function createTabs() {
  var ss = SpreadsheetApp.getActive();
  Object.keys(TABS).forEach(function (name) {
    var sh = ss.getSheetByName(name) || ss.insertSheet(name);
    if (sh.getLastRow() === 0) {
      sh.appendRow(TABS[name]);
      sh.setFrozenRows(1);
      sh.getRange(1, 1, 1, TABS[name].length).setFontWeight("bold");
    }
    // keep dates and phone numbers as plain text so nothing gets reformatted
    sh.getRange("A:Z").setNumberFormat("@");
  });
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function cell_(v) {
  if (v instanceof Date) return Utilities.formatDate(v, "Asia/Kolkata", "yyyy-MM-dd");
  return v === null || v === undefined ? "" : String(v);
}

function doPost(e) {
  try {
    var body = JSON.parse(e.postData.contents);
    var props = PropertiesService.getScriptProperties();
    var secret = props.getProperty("VAYAL_SECRET");
    if (!secret || body.secret !== secret) return json_({ ok: false, error: "bad secret" });
    var sh = SpreadsheetApp.getActive().getSheetByName(body.tab);
    if (!sh) return json_({ ok: false, error: "no tab " + body.tab });

    if (body.action === "read") {
      var values = sh.getDataRange().getValues();
      var header = values.shift().map(String);
      var rows = values.filter(function (r) { return r.join("") !== ""; }).map(function (r) {
        var o = {};
        header.forEach(function (h, i) { o[h] = cell_(r[i]); });
        return o;
      });
      return json_({ ok: true, rows: rows });
    }

    if (body.action === "append") {
      if (!WRITABLE[body.tab]) return json_({ ok: false, error: "tab is read-only" });
      var lock = LockService.getScriptLock();
      lock.waitLock(10000);
      try {
        var head = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0].map(String);
        sh.appendRow(head.map(function (h) { return body.row[h] === undefined ? "" : String(body.row[h]); }));
      } finally {
        lock.releaseLock();
      }
      if (body.tab === "Callbacks") emailOfficer_(body.row);
      return json_({ ok: true });
    }
    return json_({ ok: false, error: "unknown action" });
  } catch (err) {
    return json_({ ok: false, error: String(err) });
  }
}

function emailOfficer_(r) {
  var to = PropertiesService.getScriptProperties().getProperty("OFFICER_EMAIL");
  if (!to) return;
  var lines = ["A farmer asked Vayal Kural for an agriculture officer callback.", "",
    "Name: " + (r.name || ""), "Phone: " + (r.phone || ""), "Village: " + (r.village || ""),
    "District: " + (r.district || ""), "Crop: " + (r.crop || ""), "Problem: " + (r.problem || ""),
    "Why escalated: " + (r.reason || ""), "Time: " + (r.timestamp || ""), "",
    "Please call back, then update the 'status' column in the Callbacks tab.",
    SpreadsheetApp.getActive().getUrl()];
  MailApp.sendEmail(to, "Vayal Kural callback: " + (r.name || "") + " (" + (r.village || "") + ")", lines.join("\n"));
}

function testEmail() {
  emailOfficer_({ name: "TEST farmer", phone: "0000000000", village: "Test", problem: "This is a test email" });
  SpreadsheetApp.getUi().alert("Test email sent (if OFFICER_EMAIL is set).");
}
