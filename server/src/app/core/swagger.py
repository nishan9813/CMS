"""Responsive Swagger UI and OpenAPI bearer-auth configuration."""

from __future__ import annotations

import html
import json
from typing import Any

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from fastapi.responses import HTMLResponse

from app.core.config import Settings

BEARER_SCHEME_NAME = "BearerAuth"

# Endpoint path suffixes that automatically authorize Swagger UI when they
# return a 2xx JSON response containing `access_token` (or `data.access_token`).
AUTO_AUTH_PATHS: tuple[str, ...] = (
    "/auth/login",
    "/auth/token",
    "/auth/refresh",
)

# Endpoint path suffixes that automatically clear stored authorization on 2xx.
AUTO_LOGOUT_PATHS: tuple[str, ...] = (
    "/auth/logout",
)

SWAGGER_UI_PARAMETERS: dict[str, Any] = {
    "persistAuthorization": True,
    "displayRequestDuration": True,
    "filter": True,
    "tryItOutEnabled": True,
    "docExpansion": "list",
    "deepLinking": True,
    "defaultModelsExpandDepth": 1,
}

_SWAGGER_CSS_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css"
_SWAGGER_JS_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"
_SWAGGER_FAVICON_URL = "https://fastapi.tiangolo.com/img/favicon.png"


def configure_openapi(app: FastAPI) -> None:
    """Attach a global Bearer JWT security scheme to the OpenAPI schema.

    Public routes (e.g., health checks) opt out with ``openapi_extra={"security": []}``.
    """

    def custom_openapi() -> dict[str, Any]:
        if app.openapi_schema is not None:
            return app.openapi_schema

        openapi_schema = get_openapi(
            title=app.title,
            version=app.version,
            description=app.description,
            routes=app.routes,
        )

        components = openapi_schema.setdefault("components", {})
        security_schemes = components.setdefault("securitySchemes", {})
        security_schemes[BEARER_SCHEME_NAME] = {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": (
                "Paste a JWT token manually, or call a login/token/refresh endpoint "
                "and Swagger UI will capture `access_token` automatically."
            ),
        }
        openapi_schema["security"] = [{BEARER_SCHEME_NAME: []}]

        app.openapi_schema = openapi_schema
        return openapi_schema

    app.openapi = custom_openapi  # type: ignore[method-assign]


def _build_swagger_html(
    *,
    title: str,
    openapi_url: str,
    ui_parameters: dict[str, Any],
) -> str:
    """Build responsive Swagger UI HTML with automatic Bearer token capture."""
    escaped_title = html.escape(title)
    openapi_url_js = json.dumps(openapi_url)
    scheme_name_js = json.dumps(BEARER_SCHEME_NAME)
    auth_paths_js = json.dumps(list(AUTO_AUTH_PATHS))
    logout_paths_js = json.dumps(list(AUTO_LOGOUT_PATHS))
    params_js = json.dumps(ui_parameters)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escaped_title}</title>
  <link rel="icon" href="{_SWAGGER_FAVICON_URL}" />
  <link rel="stylesheet" href="{_SWAGGER_CSS_URL}" />
  <style>
    *, *::before, *::after {{
      box-sizing: border-box;
    }}
    html, body {{
      margin: 0;
      padding: 0;
      overflow-x: hidden;
      background: #fafafa;
    }}
    .swagger-ui .wrapper {{
      width: 100%;
      max-width: 1280px;
      padding: 0 20px;
      margin: 0 auto;
    }}
    .swagger-ui .topbar .topbar-wrapper {{
      flex-wrap: wrap;
      gap: 10px;
    }}
    .swagger-ui .opblock-summary {{
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }}
    .swagger-ui .opblock-summary-control {{
      min-width: 0;
      flex: 1 1 220px;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .swagger-ui .opblock-summary-path,
    .swagger-ui .opblock-summary-path__deprecated {{
      max-width: 100%;
      word-break: break-word;
      white-space: normal;
    }}
    .swagger-ui .table-container,
    .swagger-ui .responses-wrapper,
    .swagger-ui .opblock-body pre.microlight {{
      overflow-x: auto;
      max-width: 100%;
    }}
    .swagger-ui .dialog-ux .modal-ux {{
      width: min(94vw, 650px);
      max-height: 90vh;
      overflow-y: auto;
    }}
    .swagger-ui .scheme-container .schemes {{
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
    }}
    .swagger-ui .auth-wrapper {{
      flex-wrap: wrap;
      justify-content: flex-end;
    }}
    .swagger-ui .btn {{
      min-height: 36px;
    }}
    #swagger-auth-toast {{
      position: fixed;
      right: 16px;
      bottom: 16px;
      z-index: 9999;
      max-width: min(92vw, 340px);
      padding: 10px 14px;
      border-radius: 8px;
      font-family: system-ui, -apple-system, sans-serif;
      font-size: 13px;
      font-weight: 500;
      color: #ffffff;
      background: #0f766e;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18);
      opacity: 0;
      transform: translateY(8px);
      pointer-events: none;
      transition: opacity 0.2s ease, transform 0.2s ease;
    }}
    #swagger-auth-toast.show {{
      opacity: 1;
      transform: translateY(0);
    }}
    #swagger-auth-toast.warn {{
      background: #475569;
    }}
    @media (max-width: 768px) {{
      .swagger-ui .wrapper {{
        padding: 0 12px;
      }}
      .swagger-ui .info .title {{
        font-size: 26px;
        line-height: 1.25;
      }}
      .swagger-ui .opblock-tag {{
        font-size: 19px;
      }}
      .swagger-ui .auth-wrapper {{
        width: 100%;
        justify-content: stretch;
      }}
      .swagger-ui .auth-wrapper .authorize {{
        width: 100%;
      }}
      .swagger-ui .execute-wrapper,
      .swagger-ui .btn-group {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
      }}
      .swagger-ui .execute-wrapper .btn,
      .swagger-ui .btn-group .btn {{
        width: 100%;
      }}
      .swagger-ui .parameters-col_description input,
      .swagger-ui .parameters-col_description textarea,
      .swagger-ui .parameters-col_description select {{
        width: 100%;
        max-width: 100%;
      }}
    }}
  </style>
</head>
<body>
  <div id="swagger-ui"></div>
  <div id="swagger-auth-toast" role="status" aria-live="polite"></div>
  <script src="{_SWAGGER_JS_URL}"></script>
  <script>
    (function () {{
      const SCHEME_NAME = {scheme_name_js};
      const AUTO_AUTH_PATHS = {auth_paths_js};
      const AUTO_LOGOUT_PATHS = {logout_paths_js};
      const UI_PARAMS = {params_js};

      let toastTimer = null;

      function showToast(message, isWarn) {{
        const el = document.getElementById("swagger-auth-toast");
        if (!el) return;
        el.textContent = message;
        el.className = isWarn ? "show warn" : "show";
        if (toastTimer) clearTimeout(toastTimer);
        toastTimer = setTimeout(() => {{
          el.className = isWarn ? "warn" : "";
        }}, 2800);
      }}

      function getPathname(urlStr) {{
        try {{
          return new URL(urlStr, window.location.origin).pathname;
        }} catch (_err) {{
          return "";
        }}
      }}

      function matchesAnySuffix(pathname, suffixes) {{
        return suffixes.some((suffix) => pathname === suffix || pathname.endsWith(suffix));
      }}

      function extractAccessToken(response) {{
        let payload = response.obj;
        if (!payload && typeof response.text === "string") {{
          try {{
            payload = JSON.parse(response.text);
          }} catch (_err) {{
            return null;
          }}
        }}
        if (!payload || typeof payload !== "object") return null;

        const raw =
          (typeof payload.access_token === "string" && payload.access_token) ||
          (payload.data && typeof payload.data.access_token === "string" && payload.data.access_token) ||
          null;

        if (!raw) return null;
        return raw.replace(/^Bearer\\s+/i, "").trim() || null;
      }}

      window.ui = SwaggerUIBundle({{
        url: {openapi_url_js},
        dom_id: "#swagger-ui",
        presets: [SwaggerUIBundle.presets.apis],
        layout: "BaseLayout",
        ...UI_PARAMS,
        responseInterceptor: (response) => {{
          if (!response || response.status < 200 || response.status >= 300) {{
            return response;
          }}
          const pathname = getPathname(response.url || "");
          if (matchesAnySuffix(pathname, AUTO_AUTH_PATHS)) {{
            const token = extractAccessToken(response);
            if (token && window.ui && typeof window.ui.preauthorizeApiKey === "function") {{
              window.ui.preauthorizeApiKey(SCHEME_NAME, token);
              showToast("Token captured & authorized automatically.");
            }}
          }} else if (matchesAnySuffix(pathname, AUTO_LOGOUT_PATHS)) {{
            if (window.ui && window.ui.authActions && typeof window.ui.authActions.logout === "function") {{
              window.ui.authActions.logout([SCHEME_NAME]);
              showToast("Authorization cleared.", true);
            }}
          }}
          return response;
        }},
      }});
    }})();
  </script>
</body>
</html>
"""


def register_swagger_ui(app: FastAPI, settings: Settings) -> None:
    """Register the responsive, auto-authorizing Swagger UI route."""
    openapi_url = f"{settings.api_v1_prefix}/openapi.json"

    @app.get("/docs", include_in_schema=False)
    async def swagger_ui_html() -> HTMLResponse:
        return HTMLResponse(
            content=_build_swagger_html(
                title=f"{settings.app_name} - Swagger UI",
                openapi_url=openapi_url,
                ui_parameters=SWAGGER_UI_PARAMETERS,
            )
        )
