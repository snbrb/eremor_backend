import os
import secrets

from mcp.server.auth.provider import AccessToken, TokenVerifier
from dotenv import load_dotenv
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.mcpserver.exceptions import ToolError


load_dotenv()

RESOURCE_URL = "http://127.0.0.1:8000/mcp"

CLIENTS = {
    "eremor-reader": (
        "EREMOR_MCP_READER_TOKEN",
        ["knowledge:read"],
    ),
    "eremor-editor": (
        "EREMOR_MCP_EDITOR_TOKEN",
        ["knowledge:read", "knowledge:write"],
    ),
}


class EremorTokenVerifier(TokenVerifier):

   async def verify_token(self, token: str) -> AccessToken | None:
        
        #idea is to check each item in our permissiondict
        for client_id, (env_name, scopes) in CLIENTS.items():
            expected = os.environ[env_name]

            if expected and secrets.compare_digest(
                token.encode(), expected.encode()
            ):
                return AccessToken(
                    token=token,
                    client_id=client_id,
                    scopes=list(scopes),
                    resource=RESOURCE_URL,
                )

        return None



def require_scope(scope: str) -> None:
    token = get_access_token()

    if token is None or scope not in token.scopes:
        raise ToolError(f"Permission required: {scope}")