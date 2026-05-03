"""
SQLAdmin panel — mounted at /admin
Gives the team a Django-style web UI to manage users, reports, and numbers.
Login uses phone number + PIN (must be an admin user).
"""
from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from sqlalchemy.ext.asyncio import create_async_engine

from db.database import SessionLocal, db_url as _sync_db_url
from models.app import User, ScamReport, NumberReputation, Watchlist, ReportStatus
from core.security import verify_password
from core.config import settings


def _make_async_engine():
    """Build an async engine using the same resolved URL as the sync engine."""
    url = _sync_db_url
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
    elif url.startswith("sqlite:///"):
        url = url.replace("sqlite:///", "sqlite+aiosqlite:///", 1)
    return create_async_engine(url, echo=False)


async_engine = _make_async_engine()


# ---------------------------------------------------------------------------
# Authentication backend
# ---------------------------------------------------------------------------

class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        phone = form.get("username")   # we use phone number as username
        pin   = form.get("password")

        db = SessionLocal()
        try:
            user = db.query(User).filter(
                User.phone_number == phone,
                User.is_active == True,
                User.is_admin == True,
            ).first()

            if not user or not verify_password(pin, user.pin_hash):
                return False

            request.session.update({"admin_user_id": user.id, "admin_name": user.name})
            return True
        finally:
            db.close()

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return "admin_user_id" in request.session


# ---------------------------------------------------------------------------
# Model views
# ---------------------------------------------------------------------------

class UserAdmin(ModelView, model=User):
    name = "User"
    name_plural = "Users"
    icon = "fa-solid fa-users"

    # Columns shown in the list view
    column_list = [
        User.name,
        User.phone_number,
        User.is_active,
        User.is_admin,
        User.reports_count,
        User.created_at,
    ]
    column_searchable_list = [User.phone_number, User.name]
    column_sortable_list   = [User.created_at, User.reports_count]

    # Only these fields are editable — pin_hash never exposed
    form_columns = [User.name, User.phone_number, User.is_active, User.is_admin]

    can_delete = False   # deactivate instead of deleting


class ScamReportAdmin(ModelView, model=ScamReport):
    name = "Scam Report"
    name_plural = "Scam Reports"
    icon = "fa-solid fa-triangle-exclamation"

    column_list = [
        ScamReport.reported_phone,
        ScamReport.scam_type,
        ScamReport.status,
        ScamReport.amount_lost,
        ScamReport.upvotes,
        ScamReport.created_at,
    ]
    column_searchable_list = [ScamReport.reported_phone]
    column_sortable_list   = [ScamReport.created_at, ScamReport.upvotes, ScamReport.amount_lost]

    form_columns = [ScamReport.status]   # only status is editable through UI

    can_delete = False


class NumberReputationAdmin(ModelView, model=NumberReputation):
    name = "Number Reputation"
    name_plural = "Number Reputations"
    icon = "fa-solid fa-phone"

    column_list = [
        NumberReputation.phone_number,
        NumberReputation.report_count,
        NumberReputation.verified_scammer,
        NumberReputation.most_common_scam,
        NumberReputation.total_amount_stolen,
        NumberReputation.last_reported_at,
    ]
    column_searchable_list = [NumberReputation.phone_number]
    column_sortable_list   = [
        NumberReputation.report_count,
        NumberReputation.total_amount_stolen,
        NumberReputation.last_reported_at,
    ]

    form_columns = [NumberReputation.verified_scammer]


class WatchlistAdmin(ModelView, model=Watchlist):
    name = "Watchlist Entry"
    name_plural = "Watchlist"
    icon = "fa-solid fa-eye"

    column_list = [
        Watchlist.user_id,
        Watchlist.phone_number,
        Watchlist.created_at,
    ]
    column_searchable_list = [Watchlist.phone_number, Watchlist.user_id]
    column_sortable_list   = [Watchlist.created_at]

    can_create = False
    can_edit   = False


# ---------------------------------------------------------------------------
# Factory — called from main.py
# ---------------------------------------------------------------------------

def create_admin(app) -> Admin:
    auth_backend = AdminAuth(secret_key=settings.SECRET_KEY)
    admin = Admin(
        app,
        async_engine,
        authentication_backend=auth_backend,
        title="FraudGuard Admin",
        base_url="/admin",
    )
    admin.add_view(UserAdmin)
    admin.add_view(ScamReportAdmin)
    admin.add_view(NumberReputationAdmin)
    admin.add_view(WatchlistAdmin)
    return admin
