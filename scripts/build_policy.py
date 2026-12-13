"""Generate the reviewed APIM policy template. Contains no environment IDs."""
from pathlib import Path
import xml.etree.ElementTree as E
import re, html
p=E.Element('policies');i=E.SubElement(p,'inbound')
def node(parent,tag,attrs=None,text=None):
 n=E.SubElement(parent,tag,attrs or {});n.text=text;return n
def ret(parent,status,reason,body):
 r=node(parent,'return-response');node(r,'set-status',{'code':str(status),'reason':reason});h=node(r,'set-header',{'name':'Content-Type','exists-action':'override'});node(h,'value',text='application/json');h=node(r,'set-header',{'name':'x-mcp-request-id','exists-action':'override'});node(h,'value',text='@(context.RequestId.ToString())');node(r,'set-body',text=body)
v=node(i,'validate-azure-ad-token',{'tenant-id':'${tenant_id}','header-name':'Authorization','failed-validation-httpcode':'401','failed-validation-error-message':'Unauthorized','output-token-variable-name':'jwt'})
c=node(v,'client-application-ids');node(c,'application-id',text='${client_id}')
a=node(v,'audiences');node(a,'audience',text='${api_app_id}')
r=node(v,'required-claims');q=node(r,'claim',{'name':'scp','match':'any','separator':' '});node(q,'value',text='Mcp.Invoke')
# Optional SSE listening and explicit session deletion are not offered by this pilot.
methodChoose=node(i,'choose');methodWhen=node(methodChoose,'when',{'condition':'@(context.Request.Method == "GET" || context.Request.Method == "DELETE")'});ret(methodWhen,405,'Method Not Allowed','{"error":"stream_or_delete_not_supported"}')
node(i,'set-variable',{'name':'raw','value':'@(context.Request.Body.As<string>(preserveContent: true))'})
node(i,'set-variable',{'name':'decisionJson','value':'''@{
var jwt = (Jwt)context.Variables["jwt"];
var role = jwt.Claims.ContainsKey("roles") ? jwt.Claims["roles"] : new string[0];
var oid = jwt.Claims.ContainsKey("oid") ? jwt.Claims["oid"][0] : "";
var tid = jwt.Claims.ContainsKey("tid") ? jwt.Claims["tid"][0] : "";
var client = jwt.Claims.ContainsKey("azp") ? jwt.Claims["azp"][0] : "";
var result = new JObject();
result["schema"] = "mcp.lab.v1"; result["stage"] = "decision";
result["runId"] = "${run_id}"; result["gatewayResourceId"] = string.Join("/", new [] { "", "subscriptions", "${subscription_id}", "resourceGroups", "${resource_group_name}", "providers", "Microsoft.ApiManagement", "service", "${gateway_name}" });
result["gatewaySub"] = "${subscription_id}"; result["requestId"] = context.RequestId.ToString();
result["serverKey"] = "hf-lab"; result["tid"] = tid; result["userOid"] = oid;
result["principalType"] = "user"; result["clientId"] = client; result["surface"] = "${client_surface}";
result["scope"] = "Mcp.Invoke"; result["roles"] = new JArray(role);
result["policyVersion"] = "${policy_version}"; result["decision"] = "deny";
result["reason"] = "invalid_request"; result["branch"] = "deny_pre_forward";
result["sessionHeaderPresent"] = context.Request.Headers.ContainsKey("Mcp-Session-Id");
result["method"] = "unknown"; result["tool"] = "unknown"; result["action"] = "unknown";
if (oid == "" || tid != "${tenant_id}" || client != "${client_id}") { result["reason"] = "invalid_identity"; return result.ToString(Newtonsoft.Json.Formatting.None); }
if (role.Length != 1 || (role[0] != "Mcp.Reader" && role[0] != "Mcp.Analyst")) { result["reason"] = "unknown_or_conflicting_roles"; return result.ToString(Newtonsoft.Json.Formatting.None); }
var allowedHeaders = new [] { "host", "authorization", "content-type", "content-length", "accept", "accept-encoding", "accept-language", "user-agent", "connection", "mcp-protocol-version", "mcp-session-id", "origin", "traceparent", "tracestate", "x-request-id", "x-mcp-case-ref" };
var foundryHeaders = new [] { "baggage", "x-ms-useragent", "x-ms-foundry-baggage", "client-request-id", "mcp-method", "mcp-name", "x-forwarded-for" };
var fromFoundry = (string)result["surface"] == "Foundry OAuth connection";
foreach (var key in context.Request.Headers.Keys) {
 var name = key.ToLowerInvariant();
 if (allowedHeaders.Contains(name) || (fromFoundry && foundryHeaders.Contains(name))) { continue; }
 if (fromFoundry && name == "transfer-encoding"
     && !context.Request.Headers.ContainsKey("Content-Length")
     && context.Request.Headers.GetValueOrDefault("Transfer-Encoding", "").Trim().Equals("chunked", StringComparison.OrdinalIgnoreCase)) { continue; }
 result["reason"] = "unapproved_header";
 if (fromFoundry && System.Text.RegularExpressions.Regex.IsMatch(key, "^[A-Za-z0-9-]{1,48}$")) { result["rejectedHeaderName"] = name; }
 return result.ToString(Newtonsoft.Json.Formatting.None);
}
if (context.Request.Method != "POST") { result["reason"] = "unsupported_http_method"; return result.ToString(Newtonsoft.Json.Formatting.None); }
if (!context.Request.Headers.GetValueOrDefault("Content-Type", "").Split((char)59)[0].Trim().Equals("application/json", StringComparison.OrdinalIgnoreCase)) { result["reason"] = "invalid_content_type"; return result.ToString(Newtonsoft.Json.Formatting.None); }
var caseRef = context.Request.Headers.GetValueOrDefault("x-mcp-case-ref", "");
if (caseRef != "" && !System.Text.RegularExpressions.Regex.IsMatch(caseRef, "^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")) { result["reason"] = "invalid_case_reference"; return result.ToString(Newtonsoft.Json.Formatting.None); }
result["clientCaseRef"] = caseRef;
var raw = (string)context.Variables["raw"];
if (raw.Length > 16384 || raw.Contains("\\\\")) { result["reason"] = "oversized_or_escaped_body"; return result.ToString(Newtonsoft.Json.Formatting.None); }
var outside = ""; var inString = false; var escaped = false;
foreach (var c in raw) {
 if (inString) { if (escaped) { escaped=false; } else if (c == (char)92) { escaped=true; } else if (c == (char)34) { inString=false; } }
 else if (c == (char)34) { inString=true; outside += "Q"; }
 else { outside += c; }
}
if (outside.Contains("//") || outside.Contains("/*") || System.Text.RegularExpressions.Regex.IsMatch(outside, @",\\s*[}\\]]")) { result["reason"] = "nonstandard_json"; return result.ToString(Newtonsoft.Json.Formatting.None); }
var keys = System.Text.RegularExpressions.Regex.Matches(raw, "\\\"([^\\\"]*)\\\"\\\\s*:");
var seen = new System.Collections.Generic.List<string>();
foreach (System.Text.RegularExpressions.Match key in keys) { if (seen.Contains(key.Groups[1].Value)) { result["reason"] = "duplicate_field"; return result.ToString(Newtonsoft.Json.Formatting.None); } seen.Add(key.Groups[1].Value); }
try {
var obj = JObject.Parse(raw);
if ((string)obj["jsonrpc"] != "2.0" || obj.Properties().Any(x => !(new [] { "jsonrpc", "id", "method", "params" }).Contains(x.Name))) { return result.ToString(Newtonsoft.Json.Formatting.None); }
result["paramsType"] = obj["params"] == null ? "absent" : obj["params"].Type.ToString();
var method = (string)obj["method"]; result["method"] = (new [] { "initialize", "notifications/initialized", "tools/list", "tools/call", "ping", "server/discover" }).Contains(method) ? method : "unsupported";
if (context.Request.Headers.ContainsKey("mcp-method") && context.Request.Headers.GetValueOrDefault("mcp-method", "") != method) { result["reason"]="method_header_mismatch"; return result.ToString(Newtonsoft.Json.Formatting.None); }
var protocolParams = obj["params"] as JObject;
if (context.Request.Headers.ContainsKey("mcp-name") && (protocolParams == null || context.Request.Headers.GetValueOrDefault("mcp-name", "") != (string)protocolParams["name"])) { result["reason"]="name_header_mismatch"; return result.ToString(Newtonsoft.Json.Formatting.None); }
if (protocolParams != null) {
 result["protocolMetaPresent"] = protocolParams["_meta"] != null;
 if (protocolParams["_meta"] != null) {
  if (protocolParams["_meta"].Type != JTokenType.Object) { result["reason"] = "invalid_protocol_metadata"; return result.ToString(Newtonsoft.Json.Formatting.None); }
  protocolParams.Remove("_meta");
 }
 if (method == "tools/list" && protocolParams["cursor"] != null && protocolParams["cursor"].Type == JTokenType.Null) { protocolParams.Remove("cursor"); }
}
if (method == "notifications/initialized") {
 if (obj["id"] != null || (obj["params"] != null && obj["params"].Type != JTokenType.Null && (obj["params"].Type != JTokenType.Object || ((JObject)obj["params"]).Count != 0))) { return result.ToString(Newtonsoft.Json.Formatting.None); }
} else {
 if (obj["id"] == null || (obj["id"].Type != JTokenType.Integer && obj["id"].Type != JTokenType.String)) { return result.ToString(Newtonsoft.Json.Formatting.None); }
 if (fromFoundry && method == "server/discover") {
  result["decision"]="protocol"; result["reason"]="use_initialize"; result["branch"]="local_protocol_response";
  return result.ToString(Newtonsoft.Json.Formatting.None);
 }
 if (method == "initialize") {
  var a = obj["params"] as JObject;
  if (a != null) { var pv = (string)a["protocolVersion"]; result["requestedProtocol"] = System.Text.RegularExpressions.Regex.IsMatch(pv ?? "", "^[0-9]{4}-[0-9]{2}-[0-9]{2}$") ? pv : "other"; }
  if (a == null || (a["protocolVersion"] == null || a["protocolVersion"].Type != JTokenType.String) || a["clientInfo"] == null || a["capabilities"] == null || a.Properties().Any(x => !(new [] { "protocolVersion", "capabilities", "clientInfo" }).Contains(x.Name))) { result["reason"] = "invalid_initialize"; return result.ToString(Newtonsoft.Json.Formatting.None); }
 } else if (method == "tools/list" || method == "ping") {
  if (obj["params"] != null && obj["params"].Type != JTokenType.Null && (obj["params"].Type != JTokenType.Object || ((JObject)obj["params"]).Count != 0)) { return result.ToString(Newtonsoft.Json.Formatting.None); }
 } else if (method == "tools/call") {
  var a = obj["params"] as JObject;
  if (a == null || a.Count != 2 || a["name"] == null || a["arguments"] == null) { return result.ToString(Newtonsoft.Json.Formatting.None); }
  var tool = (string)a["name"]; result["tool"] = (new [] { "hf_repo_info", "hf_models_search" }).Contains(tool) ? tool : "unapproved";
  var args = a["arguments"] as JObject;
  if (args == null) { return result.ToString(Newtonsoft.Json.Formatting.None); }
  if (tool == "hf_repo_info") {
   result["action"] = "repo.overview"; result["fixture"] = "public-gpt2";
   var expected = JObject.Parse("{\\\"repos\\\":[\\\"openai-community/gpt2\\\"],\\\"kind\\\":\\\"model\\\",\\\"fields\\\":[\\\"license\\\",\\\"downloads\\\",\\\"pipelineTag\\\"]}");
   if (fromFoundry && args["revision"] != null && args["revision"].Type == JTokenType.String && (string)args["revision"] == "main") { expected["revision"] = "main"; }
   if (!JToken.DeepEquals(args, expected)) { result["reason"] = "invalid_arguments"; return result.ToString(Newtonsoft.Json.Formatting.None); }
   result["requiredRole"] = "Mcp.Reader|Mcp.Analyst";
  } else if (tool == "hf_models_search") {
   result["action"] = "repo.search"; result["fixture"] = "search-public-model";
   if (args.Count != 2 || (string)args["query"] != "gpt2" || args["limit"] == null || args["limit"].Type != JTokenType.Integer || (int)args["limit"] < 1 || (int)args["limit"] > 2) { result["reason"] = "invalid_arguments"; return result.ToString(Newtonsoft.Json.Formatting.None); }
   result["requiredRole"] = "Mcp.Analyst";
   if (role[0] != "Mcp.Analyst") { result["reason"] = "missing_analyst"; return result.ToString(Newtonsoft.Json.Formatting.None); }
  } else { result["reason"] = "unapproved_tool"; return result.ToString(Newtonsoft.Json.Formatting.None); }
 } else { result["reason"] = "unsupported_method"; return result.ToString(Newtonsoft.Json.Formatting.None); }
}
result["matchedRole"] = role[0]; result["decision"] = "allow"; result["reason"] = "allowed"; result["branch"] = "allow_pre_forward";
return result.ToString(Newtonsoft.Json.Formatting.None);
} catch { result["reason"] = "malformed"; return result.ToString(Newtonsoft.Json.Formatting.None); }
}'''})
# Session ownership check before any allow can reach the backend.
node(i,'set-variable',{'name':'sessionOwner','value':'@{ var e=JObject.Parse((string)context.Variables["decisionJson"]); return (string)e["tid"] + "|" + (string)e["userOid"]; }'})
ch=node(i,'choose');wh=node(ch,'when',{'condition':'@(context.Request.Headers.ContainsKey("Mcp-Session-Id") && (string)JObject.Parse((string)context.Variables["decisionJson"])["decision"] == "allow")'})
node(wh,'cache-lookup-value',{'key':'@("mcp-session:" + context.Request.Headers.GetValueOrDefault("Mcp-Session-Id", ""))','variable-name':'storedOwner'})
ch2=node(wh,'choose');bad=node(ch2,'when',{'condition':'@(!context.Variables.ContainsKey("storedOwner") || (string)context.Variables["storedOwner"] != (string)context.Variables["sessionOwner"])'})
node(bad,'set-variable',{'name':'decisionJson','value':'@{ var e = JObject.Parse((string)context.Variables["decisionJson"]); e["decision"]="deny"; e["reason"]="session_mismatch"; e["branch"]="deny_pre_forward"; return e.ToString(Newtonsoft.Json.Formatting.None); }'})
# Native APIM frontend is stateless when initialize returns no session header.
# Validate any supplied session against its verified owner; every request still validates JWT.
ch=node(i,'choose');bad=node(ch,'when',{'condition':'@((string)JObject.Parse((string)context.Variables["decisionJson"])["decision"] == "allow" && (string)JObject.Parse((string)context.Variables["decisionJson"])["method"] != "initialize" && context.Request.Headers.ContainsKey("Mcp-Session-Id") && context.Request.Headers.GetValueOrDefault("Mcp-Session-Id", "") == "")'})
node(bad,'set-variable',{'name':'decisionJson','value':'@{ var e = JObject.Parse((string)context.Variables["decisionJson"]); e["decision"]="deny"; e["reason"]="missing_session"; e["branch"]="deny_pre_forward"; return e.ToString(Newtonsoft.Json.Formatting.None); }'})
t=node(i,'trace',{'source':'mcp-pilot','severity':'information'});node(t,'message',text='mcp.decision');node(t,'metadata',{'name':'audit','value':'@((string)context.Variables["decisionJson"])'})
# A legacy MCP endpoint signals the modern discovery probe to use initialize.
negotiation = node(i, 'choose')
fallback = node(negotiation, 'when', {'condition': '@((string)JObject.Parse((string)context.Variables["decisionJson"])["reason"] == "use_initialize")'})
ret(fallback, 200, "OK", '@{ var reply = new JObject(); reply["jsonrpc"] = "2.0"; reply["id"] = JObject.Parse((string)context.Variables["raw"])["id"]; var err = new JObject(); err["code"] = -32601; err["message"] = "Method not found"; reply["error"] = err; return reply.ToString(Newtonsoft.Json.Formatting.None); }')
c=node(i,'choose');w=node(c,'when',{'condition':'@((string)JObject.Parse((string)context.Variables["decisionJson"])["decision"] != "allow")'});ret(w,403,'Forbidden','{"error":"mcp_policy_denied"}')
# Protocol metadata never affects action authorization and is not sent to the vendor.
node(i,'set-body',text='@{ var o=JObject.Parse((string)context.Variables["raw"]); var p=o["params"] as JObject; if (p != null) { p.Remove("_meta"); if ((string)o["method"] == "tools/list" && p["cursor"] != null && p["cursor"].Type == JTokenType.Null) { p.Remove("cursor"); } } return o.ToString(Newtonsoft.Json.Formatting.None); }')
for diagnostic_header in ['baggage', 'x-ms-useragent', 'x-ms-foundry-baggage', 'client-request-id']:
 node(i,'set-header',{'name':diagnostic_header,'exists-action':'delete'})
node(i,'set-header',{'name':'Authorization','exists-action':'delete'});node(i,'set-header',{'name':'Cookie','exists-action':'delete'});node(i,'set-header',{'name':'x-mcp-case-ref','exists-action':'delete'})
node(i,'set-backend-service',{'backend-id':'hf-ptc'})
node(i,'rewrite-uri',{'template':'/mcp','copy-unmatched-params':'false'})
q=node(i,'set-query-parameter',{'name':'bouquet','exists-action':'override'});node(q,'value',text='ptc')
b=node(p,'backend');node(b,'forward-request',{'buffer-response':'false','timeout':'60'})
o=node(p,'outbound');h=node(o,'set-header',{'name':'x-mcp-request-id','exists-action':'override'});node(h,'value',text='@(context.RequestId.ToString())')
c=node(o,'choose');w=node(c,'when',{'condition':'@(context.Response.Headers.ContainsKey("Mcp-Session-Id") && context.Variables.ContainsKey("sessionOwner"))'})
node(w,'cache-store-value',{'key':'@("mcp-session:" + context.Response.Headers.GetValueOrDefault("Mcp-Session-Id", ""))','value':'@((string)context.Variables["sessionOwner"])','duration':'600'})
t=node(o,'trace',{'source':'mcp-pilot','severity':'information'});node(t,'message',text='mcp.transport');node(t,'metadata',{'name':'audit','value':'@{ var e = JObject.Parse((string)context.Variables["decisionJson"]); e["stage"]="transport"; e["transportStatus"]=context.Response.StatusCode; e["responseSessionHeaderPresent"]=context.Response.Headers.ContainsKey("Mcp-Session-Id"); return e.ToString(Newtonsoft.Json.Formatting.None); }'})
e=node(p,'on-error');t=node(e,'trace',{'source':'mcp-pilot','severity':'information'});node(t,'message',text='mcp.error');node(t,'metadata',{'name':'audit','value':'@{ var e = context.Variables.ContainsKey("decisionJson") ? JObject.Parse((string)context.Variables["decisionJson"]) : new JObject(); e["schema"]="mcp.lab.v1"; e["stage"]="error"; e["runId"]="${run_id}"; e["serverKey"]="hf-lab"; e["requestId"]=context.RequestId.ToString(); e["errorClass"]=context.LastError.Source; return e.ToString(Newtonsoft.Json.Formatting.None); }'})
r=node(e,'return-response');node(r,'set-status',{'code':'@(!context.Variables.ContainsKey("jwt") ? 401 : 502)','reason':'@(!context.Variables.ContainsKey("jwt") ? "Unauthorized" : "Gateway processing failed")'});h=node(r,'set-header',{'name':'WWW-Authenticate','exists-action':'override'});node(h,'value',text='Bearer resource_metadata="${gateway_url}/mcp-auth/.well-known/oauth-protected-resource"');h=node(r,'set-header',{'name':'x-mcp-request-id','exists-action':'override'});node(h,'value',text='@(context.RequestId.ToString())');h=node(r,'set-header',{'name':'Content-Type','exists-action':'override'});node(h,'value',text='application/json');node(r,'set-body',text='{"error":"authentication_or_gateway_processing_failed"}')
E.indent(p, space="\t")
xml=E.tostring(p,encoding='unicode').replace('\n', '\r\n').replace('&#10;', '\n')
def raw_expression(match):
    # APIM rawxml's expression reader must see real C# quote characters.
    value=html.unescape(match.group(2)).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
    return match.group(1)+'="'+value+'"'
xml=re.sub(r'(\b(?:value|condition|key|code|reason))="(@(?:\{|\().*?)"',raw_expression,xml,flags=re.S)
Path('policy/mcp.xml.tftpl').write_bytes(xml.encode())
print('Generated environment-free candidate policy; Azure compilation and live tests are still required.')
