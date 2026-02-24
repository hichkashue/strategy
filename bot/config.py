from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    telegram_token: str = Field(..., alias="TELEGRAM_TOKEN")
    allowed_chat_id: int = Field(..., alias="ALLOWED_CHAT_ID")

    event_slug: str = Field("btc-updown-5m-1771848600", alias="POLYMARKET_EVENT_SLUG")
    poll_interval_sec: int = Field(12, alias="POLL_INTERVAL_SEC")

    default_order_usd: float = Field(10.0, alias="DEFAULT_ORDER_USD")
    default_max_entry_price: float = Field(0.40, alias="DEFAULT_MAX_ENTRY_PRICE")

    paper_mode: bool = Field(True, alias="PAPER_MODE")
    sqlite_path: str = Field("bot.db", alias="SQLITE_PATH")

    # live trading placeholders
    polymarket_api_key: str | None = Field(None, alias="POLYMARKET_API_KEY")
    polymarket_secret: str | None = Field(None, alias="POLYMARKET_SECRET")
    polymarket_passphrase: str | None = Field(None, alias="POLYMARKET_PASSPHRASE")
    private_key: str | None = Field(None, alias="POLYMARKET_PRIVATE_KEY")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
