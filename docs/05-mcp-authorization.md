# MCP authorization

A protected MCP server acts as an OAuth 2.1 resource server. The authorization model builds on the OAuth 2.1 draft (`draft-ietf-oauth-v2-1-13`), RFCs 6750, 8414, 7591, 8707, 9728, and 9207, the Client ID Metadata Documents draft, and OpenID Connect Discovery 1.0. [MCP authorization specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)

## Discovery and token request

1. The resource server must publish OAuth 2.0 Protected Resource Metadata (RFC 9728). A 401 Bearer challenge can direct the client there with `resource_metadata`. When the challenge has no `resource_metadata` parameter, the client requests the RFC 9728 well-known URI built from the MCP server URL (`/.well-known/oauth-protected-resource`, with the server's path appended for path-based servers) to find the authorization server.
2. The authorization server must publish RFC 8414 metadata or OpenID Connect Discovery. The client must support both discovery methods.
3. The client must implement Resource Indicators (RFC 8707) and send the `resource` parameter in both authorization and token requests. The authorization code flow uses PKCE. [MCP authorization specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)

## Audience and scope

Validate that the access token was issued for this MCP server. The client must send tokens issued by the server's authorization server. The server must reject tokens issued for another resource and must never pass incoming tokens to downstream APIs. Acquire a separate token for each downstream audience. [MCP authorization specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)

If a valid token lacks a required scope, the server should respond with 403 and a Bearer challenge containing `error="insufficient_scope"`, `scope`, and `resource_metadata`. The client should step up for the needed scope. [MCP authorization specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)

## Client registration

Client ID Metadata Documents are the recommended registration option. Pre-registration is also an option. Dynamic Client Registration is optional and deprecated, with support retained for compatibility. [MCP authorization specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)

The [resource server sample](../samples/mcp-resource-server/) serves metadata, checks token audience and scope, and returns 401 or 403 challenges. Its tools execute locally.
