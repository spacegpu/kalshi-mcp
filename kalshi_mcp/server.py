from __future__ import annotations

from typing import Any, Literal
from uuid import uuid4

from fastmcp import FastMCP

from kalshi_mcp.client import KalshiClient, compact_params


mcp = FastMCP("Kalshi")


def client() -> KalshiClient:
    return KalshiClient()


def require_trading_enabled(kalshi: KalshiClient, action: str, confirm: bool) -> None:
    if not kalshi.settings.enable_trading:
        raise RuntimeError(f"Set KALSHI_ENABLE_TRADING=true to enable {action}.")
    if not confirm:
        raise RuntimeError(f"Pass confirm=true to acknowledge this tool will {action}.")


@mcp.tool(name="exchange_status", tags={"exchange"})
async def get_exchange_status() -> dict[str, Any]:
    """Return Kalshi exchange status."""
    return await client().get("/exchange/status")


@mcp.tool(name="exchange_schedule", tags={"exchange"})
async def get_exchange_schedule() -> dict[str, Any]:
    """Return Kalshi exchange schedule."""
    return await client().get("/exchange/schedule")


@mcp.tool(name="exchange_announcements", tags={"exchange"})
async def get_exchange_announcements() -> dict[str, Any]:
    """Return exchange-wide announcements."""
    return await client().get("/exchange/announcements")


@mcp.tool(name="exchange_user_data_timestamp", tags={"exchange"})
async def get_user_data_timestamp() -> dict[str, Any]:
    """Return the authenticated user's approximate data freshness timestamp."""
    return await client().get("/exchange/user_data_timestamp", authenticated=True)


@mcp.tool(name="market_list", tags={"market"})
async def list_markets(
    limit: int = 100,
    cursor: str | None = None,
    event_ticker: str | None = None,
    series_ticker: str | None = None,
    min_created_ts: int | None = None,
    max_created_ts: int | None = None,
    min_updated_ts: int | None = None,
    min_close_ts: int | None = None,
    max_close_ts: int | None = None,
    min_settled_ts: int | None = None,
    max_settled_ts: int | None = None,
    status: Literal["unopened", "open", "paused", "closed", "settled"] | None = None,
    tickers: str | None = None,
    mve_filter: Literal["only", "exclude"] | None = None,
) -> dict[str, Any]:
    """List Kalshi markets with optional filters."""
    return await client().get(
        "/markets",
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "event_ticker": event_ticker,
                "series_ticker": series_ticker,
                "min_created_ts": min_created_ts,
                "max_created_ts": max_created_ts,
                "min_updated_ts": min_updated_ts,
                "min_close_ts": min_close_ts,
                "max_close_ts": max_close_ts,
                "min_settled_ts": min_settled_ts,
                "max_settled_ts": max_settled_ts,
                "status": status,
                "tickers": tickers,
                "mve_filter": mve_filter,
            }
        ),
    )


@mcp.tool(name="market_get", tags={"market"})
async def get_market(ticker: str) -> dict[str, Any]:
    """Fetch one market by ticker."""
    return await client().get(f"/markets/{ticker}")


@mcp.tool(name="market_orderbook", tags={"market"})
async def get_market_orderbook(ticker: str, depth: int | None = None) -> dict[str, Any]:
    """Fetch the orderbook for a market ticker."""
    return await client().get(
        f"/markets/{ticker}/orderbook",
        params=compact_params({"depth": depth}),
    )


@mcp.tool(name="market_orderbooks", tags={"market"})
async def get_multiple_market_orderbooks(tickers: list[str]) -> dict[str, Any]:
    """Fetch orderbooks for up to 100 market tickers."""
    return await client().get(
        "/markets/orderbooks",
        params={"tickers": tickers},
        authenticated=True,
    )


@mcp.tool(name="market_trades", tags={"market"})
async def get_trades(
    limit: int = 100,
    cursor: str | None = None,
    ticker: str | None = None,
    min_ts: int | None = None,
    max_ts: int | None = None,
    is_block_trade: bool | None = None,
) -> dict[str, Any]:
    """List public trades across markets or for one market ticker."""
    return await client().get(
        "/markets/trades",
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "ticker": ticker,
                "min_ts": min_ts,
                "max_ts": max_ts,
                "is_block_trade": is_block_trade,
            }
        ),
    )


@mcp.tool(name="market_candlesticks", tags={"market"})
async def get_market_candlesticks(
    series_ticker: str,
    ticker: str,
    start_ts: int,
    end_ts: int,
    period_interval: Literal[1, 60, 1440],
    include_latest_before_start: bool | None = None,
) -> dict[str, Any]:
    """Fetch market candlesticks for a ticker within a series."""
    return await client().get(
        f"/series/{series_ticker}/markets/{ticker}/candlesticks",
        params=compact_params(
            {
                "start_ts": start_ts,
                "end_ts": end_ts,
                "period_interval": period_interval,
                "include_latest_before_start": include_latest_before_start,
            }
        ),
    )


@mcp.tool(name="series_list", tags={"series"})
async def list_series(
    category: str | None = None,
    tags: str | None = None,
    include_product_metadata: bool | None = None,
    include_volume: bool | None = None,
    min_updated_ts: int | None = None,
) -> dict[str, Any]:
    """List Kalshi series templates."""
    return await client().get(
        "/series",
        params=compact_params(
            {
                "category": category,
                "tags": tags,
                "include_product_metadata": include_product_metadata,
                "include_volume": include_volume,
                "min_updated_ts": min_updated_ts,
            }
        ),
    )


@mcp.tool(name="series_get", tags={"series"})
async def get_series(series_ticker: str) -> dict[str, Any]:
    """Fetch one Kalshi series by ticker."""
    return await client().get(f"/series/{series_ticker}")


@mcp.tool(name="event_list", tags={"event"})
async def list_events(
    limit: int = 100,
    cursor: str | None = None,
    status: Literal["unopened", "open", "closed", "settled"] | None = None,
    series_ticker: str | None = None,
    with_nested_markets: bool | None = None,
) -> dict[str, Any]:
    """List Kalshi events with optional filters."""
    return await client().get(
        "/events",
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "status": status,
                "series_ticker": series_ticker,
                "with_nested_markets": with_nested_markets,
            }
        ),
    )


@mcp.tool(name="event_get", tags={"event"})
async def get_event(event_ticker: str, with_nested_markets: bool | None = None) -> dict[str, Any]:
    """Fetch one event by event ticker."""
    return await client().get(
        f"/events/{event_ticker}",
        params=compact_params({"with_nested_markets": with_nested_markets}),
    )


@mcp.tool(name="event_metadata", tags={"event"})
async def get_event_metadata(event_ticker: str) -> dict[str, Any]:
    """Fetch metadata for one event."""
    return await client().get(f"/events/{event_ticker}/metadata")


@mcp.tool(name="event_fee_changes", tags={"event"})
async def get_event_fee_changes(
    event_ticker: str | None = None,
    limit: int = 100,
    cursor: str | None = None,
) -> dict[str, Any]:
    """Fetch event fee changes, optionally filtered by event ticker."""
    return await client().get(
        "/events/fee_changes",
        params=compact_params(
            {
                "event_ticker": event_ticker,
                "limit": limit,
                "cursor": cursor,
            }
        ),
    )


@mcp.tool(name="event_candlesticks", tags={"event"})
async def get_event_candlesticks(
    series_ticker: str,
    event_ticker: str,
    start_ts: int,
    end_ts: int,
    period_interval: Literal[1, 60, 1440],
) -> dict[str, Any]:
    """Fetch aggregate candlesticks for one event."""
    return await client().get(
        f"/series/{series_ticker}/events/{event_ticker}/candlesticks",
        params=compact_params(
            {
                "start_ts": start_ts,
                "end_ts": end_ts,
                "period_interval": period_interval,
            }
        ),
    )


@mcp.tool(name="event_multivariate_list", tags={"event"})
async def list_multivariate_events(
    limit: int = 100,
    cursor: str | None = None,
    series_ticker: str | None = None,
    collection_ticker: str | None = None,
) -> dict[str, Any]:
    """List multivariate events."""
    return await client().get(
        "/events/multivariate",
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "series_ticker": series_ticker,
                "collection_ticker": collection_ticker,
            }
        ),
    )


@mcp.tool(name="portfolio_balance", tags={"portfolio"})
async def get_balance() -> dict[str, Any]:
    """Return the authenticated user's balance and portfolio value."""
    return await client().get("/portfolio/balance", authenticated=True)


@mcp.tool(name="portfolio_subaccount_balances", tags={"portfolio"})
async def get_all_subaccount_balances() -> dict[str, Any]:
    """Return balances for all subaccounts."""
    return await client().get("/portfolio/subaccounts/balances", authenticated=True)


@mcp.tool(name="portfolio_positions", tags={"portfolio"})
async def get_positions(
    limit: int = 100,
    cursor: str | None = None,
    count_filter: str | None = None,
    ticker: str | None = None,
    event_ticker: str | None = None,
    subaccount: int | None = None,
) -> dict[str, Any]:
    """Return the authenticated user's market positions."""
    return await client().get(
        "/portfolio/positions",
        authenticated=True,
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "count_filter": count_filter,
                "ticker": ticker,
                "event_ticker": event_ticker,
                "subaccount": subaccount,
            }
        ),
    )


@mcp.tool(name="portfolio_fills", tags={"portfolio"})
async def get_fills(
    limit: int = 100,
    cursor: str | None = None,
    ticker: str | None = None,
    order_id: str | None = None,
    min_ts: int | None = None,
    max_ts: int | None = None,
    subaccount: int | None = None,
) -> dict[str, Any]:
    """Return the authenticated user's fills."""
    return await client().get(
        "/portfolio/fills",
        authenticated=True,
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "ticker": ticker,
                "order_id": order_id,
                "min_ts": min_ts,
                "max_ts": max_ts,
                "subaccount": subaccount,
            }
        ),
    )


@mcp.tool(name="portfolio_settlements", tags={"portfolio"})
async def get_settlements(
    limit: int = 100,
    cursor: str | None = None,
    ticker: str | None = None,
    min_ts: int | None = None,
    max_ts: int | None = None,
) -> dict[str, Any]:
    """Return the authenticated user's settlement history."""
    return await client().get(
        "/portfolio/settlements",
        authenticated=True,
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "ticker": ticker,
                "min_ts": min_ts,
                "max_ts": max_ts,
            }
        ),
    )


@mcp.tool(name="portfolio_deposits", tags={"portfolio"})
async def get_deposits(limit: int = 100, cursor: str | None = None) -> dict[str, Any]:
    """Return the authenticated user's deposit history."""
    return await client().get(
        "/portfolio/deposits",
        authenticated=True,
        params=compact_params({"limit": limit, "cursor": cursor}),
    )


@mcp.tool(name="portfolio_withdrawals", tags={"portfolio"})
async def get_withdrawals(limit: int = 100, cursor: str | None = None) -> dict[str, Any]:
    """Return the authenticated user's withdrawal history."""
    return await client().get(
        "/portfolio/withdrawals",
        authenticated=True,
        params=compact_params({"limit": limit, "cursor": cursor}),
    )


@mcp.tool(name="order_list", tags={"order"})
async def get_orders(
    limit: int = 100,
    cursor: str | None = None,
    ticker: str | None = None,
    event_ticker: str | None = None,
    min_ts: int | None = None,
    max_ts: int | None = None,
    status: str | None = None,
    subaccount: int | None = None,
) -> dict[str, Any]:
    """Return the authenticated user's orders."""
    return await client().get(
        "/portfolio/orders",
        authenticated=True,
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "ticker": ticker,
                "event_ticker": event_ticker,
                "min_ts": min_ts,
                "max_ts": max_ts,
                "status": status,
                "subaccount": subaccount,
            }
        ),
    )


@mcp.tool(name="order_get", tags={"order"})
async def get_order(order_id: str) -> dict[str, Any]:
    """Return one authenticated user order by ID."""
    return await client().get(f"/portfolio/orders/{order_id}", authenticated=True)


@mcp.tool(name="order_queue_position", tags={"order"})
async def get_order_queue_position(order_id: str) -> dict[str, Any]:
    """Return queue position for one order."""
    return await client().get(f"/portfolio/orders/{order_id}/queue_position", authenticated=True)


@mcp.tool(name="order_queue_positions", tags={"order"})
async def get_queue_positions_for_orders(
    market_tickers: str | None = None,
    event_ticker: str | None = None,
    subaccount: int | None = None,
) -> dict[str, Any]:
    """Return queue positions for matching resting orders."""
    return await client().get(
        "/portfolio/orders/queue_positions",
        authenticated=True,
        params=compact_params(
            {
                "market_tickers": market_tickers,
                "event_ticker": event_ticker,
                "subaccount": subaccount,
            }
        ),
    )


@mcp.tool(name="order_create", tags={"order", "write"})
async def create_order(
    ticker: str,
    side: Literal["bid", "ask"],
    count: str,
    price: str,
    time_in_force: Literal["fill_or_kill", "good_till_canceled", "immediate_or_cancel"],
    self_trade_prevention_type: Literal["taker_at_cross", "maker"],
    client_order_id: str | None = None,
    expiration_time: int | None = None,
    post_only: bool | None = None,
    cancel_order_on_pause: bool | None = None,
    reduce_only: bool | None = None,
    subaccount: int = 0,
    order_group_id: str | None = None,
    exchange_index: int = 0,
    confirm: bool = False,
) -> dict[str, Any]:
    """Create a V2 Kalshi order. Requires KALSHI_ENABLE_TRADING=true and confirm=true."""
    kalshi = client()
    require_trading_enabled(kalshi, "place a real order", confirm)

    return await kalshi.post(
        "/portfolio/events/orders",
        json=compact_params(
            {
                "ticker": ticker,
                "side": side,
                "count": count,
                "price": price,
                "time_in_force": time_in_force,
                "self_trade_prevention_type": self_trade_prevention_type,
                "client_order_id": client_order_id or str(uuid4()),
                "expiration_time": expiration_time,
                "post_only": post_only,
                "cancel_order_on_pause": cancel_order_on_pause,
                "reduce_only": reduce_only,
                "subaccount": subaccount,
                "order_group_id": order_group_id,
                "exchange_index": exchange_index,
            }
        ),
    )


@mcp.tool(name="order_cancel", tags={"order", "write"})
async def cancel_order(order_id: str, confirm: bool = False) -> dict[str, Any]:
    """Cancel a V2 event-market order. Requires KALSHI_ENABLE_TRADING=true and confirm=true."""
    kalshi = client()
    require_trading_enabled(kalshi, "cancel an order", confirm)

    return await kalshi.delete(f"/portfolio/events/orders/{order_id}")


@mcp.tool(name="account_api_limits", tags={"account"})
async def get_account_api_limits() -> dict[str, Any]:
    """Return the authenticated user's API limits."""
    return await client().get("/account/limits", authenticated=True)


@mcp.tool(name="account_api_usage_volume_progress", tags={"account"})
async def get_account_api_usage_level_volume_progress() -> dict[str, Any]:
    """Return authenticated user's progress toward volume-based API tiers."""
    return await client().get("/account/api_usage_level/volume_progress", authenticated=True)


@mcp.tool(name="account_endpoint_costs", tags={"account"})
async def list_non_default_endpoint_costs() -> dict[str, Any]:
    """Return endpoints whose token cost differs from the default."""
    return await client().get("/account/endpoint_costs")


@mcp.tool(name="account_api_keys", tags={"account"})
async def get_api_keys() -> dict[str, Any]:
    """List API keys for the authenticated user."""
    return await client().get("/api_keys", authenticated=True)


@mcp.tool(name="historical_cutoffs", tags={"historical"})
async def get_historical_cutoff_timestamps() -> dict[str, Any]:
    """Return cutoff timestamps separating live and historical data."""
    return await client().get("/historical/cutoff")


@mcp.tool(name="historical_market_list", tags={"historical"})
async def get_historical_markets(
    limit: int = 100,
    cursor: str | None = None,
    event_ticker: str | None = None,
    series_ticker: str | None = None,
    status: Literal["unopened", "open", "paused", "closed", "settled"] | None = None,
    tickers: str | None = None,
) -> dict[str, Any]:
    """List markets archived to Kalshi historical data."""
    return await client().get(
        "/historical/markets",
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "event_ticker": event_ticker,
                "series_ticker": series_ticker,
                "status": status,
                "tickers": tickers,
            }
        ),
    )


@mcp.tool(name="historical_market_get", tags={"historical"})
async def get_historical_market(ticker: str) -> dict[str, Any]:
    """Fetch one archived historical market by ticker."""
    return await client().get(f"/historical/markets/{ticker}")


@mcp.tool(name="historical_market_candlesticks", tags={"historical"})
async def get_historical_market_candlesticks(
    ticker: str,
    start_ts: int,
    end_ts: int,
    period_interval: Literal[1, 60, 1440],
    include_latest_before_start: bool | None = None,
) -> dict[str, Any]:
    """Fetch candlesticks for an archived historical market."""
    return await client().get(
        f"/historical/markets/{ticker}/candlesticks",
        params=compact_params(
            {
                "start_ts": start_ts,
                "end_ts": end_ts,
                "period_interval": period_interval,
                "include_latest_before_start": include_latest_before_start,
            }
        ),
    )


@mcp.tool(name="historical_trades", tags={"historical"})
async def get_historical_trades(
    limit: int = 100,
    cursor: str | None = None,
    ticker: str | None = None,
    min_ts: int | None = None,
    max_ts: int | None = None,
    is_block_trade: bool | None = None,
) -> dict[str, Any]:
    """List archived historical trades."""
    return await client().get(
        "/historical/trades",
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "ticker": ticker,
                "min_ts": min_ts,
                "max_ts": max_ts,
                "is_block_trade": is_block_trade,
            }
        ),
    )


@mcp.tool(name="historical_orders", tags={"historical"})
async def get_historical_orders(
    limit: int = 100,
    cursor: str | None = None,
    ticker: str | None = None,
    event_ticker: str | None = None,
    min_ts: int | None = None,
    max_ts: int | None = None,
    status: str | None = None,
) -> dict[str, Any]:
    """List authenticated user's archived historical orders."""
    return await client().get(
        "/historical/orders",
        authenticated=True,
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "ticker": ticker,
                "event_ticker": event_ticker,
                "min_ts": min_ts,
                "max_ts": max_ts,
                "status": status,
            }
        ),
    )


@mcp.tool(name="historical_fills", tags={"historical"})
async def get_historical_fills(
    limit: int = 100,
    cursor: str | None = None,
    ticker: str | None = None,
    order_id: str | None = None,
    min_ts: int | None = None,
    max_ts: int | None = None,
) -> dict[str, Any]:
    """List authenticated user's archived historical fills."""
    return await client().get(
        "/historical/fills",
        authenticated=True,
        params=compact_params(
            {
                "limit": limit,
                "cursor": cursor,
                "ticker": ticker,
                "order_id": order_id,
                "min_ts": min_ts,
                "max_ts": max_ts,
            }
        ),
    )


@mcp.tool(name="communications_id", tags={"communications"})
async def get_communications_id() -> dict[str, Any]:
    """Return the authenticated user's communications ID."""
    return await client().get("/communications/id", authenticated=True)


@mcp.tool(name="rfq_list", tags={"communications", "rfq"})
async def get_rfqs(limit: int = 100, cursor: str | None = None) -> dict[str, Any]:
    """List RFQs visible to the authenticated user."""
    return await client().get(
        "/communications/rfqs",
        authenticated=True,
        params=compact_params({"limit": limit, "cursor": cursor}),
    )


@mcp.tool(name="rfq_get", tags={"communications", "rfq"})
async def get_rfq(rfq_id: str) -> dict[str, Any]:
    """Fetch one RFQ by ID."""
    return await client().get(f"/communications/rfqs/{rfq_id}", authenticated=True)


@mcp.tool(name="quote_list", tags={"communications", "quote"})
async def get_quotes(limit: int = 100, cursor: str | None = None) -> dict[str, Any]:
    """List quotes visible to the authenticated user."""
    return await client().get(
        "/communications/quotes",
        authenticated=True,
        params=compact_params({"limit": limit, "cursor": cursor}),
    )


@mcp.tool(name="quote_get", tags={"communications", "quote"})
async def get_quote(quote_id: str) -> dict[str, Any]:
    """Fetch one quote by ID."""
    return await client().get(f"/communications/quotes/{quote_id}", authenticated=True)


@mcp.tool(name="rfq_create", tags={"communications", "rfq", "write"})
async def create_rfq(
    ticker: str,
    side: str,
    count: str,
    confirm: bool = False,
) -> dict[str, Any]:
    """Create an RFQ. Requires KALSHI_ENABLE_TRADING=true and confirm=true."""
    kalshi = client()
    require_trading_enabled(kalshi, "create an RFQ", confirm)
    return await kalshi.post(
        "/communications/rfqs",
        json=compact_params({"ticker": ticker, "side": side, "count": count}),
    )


@mcp.tool(name="rfq_delete", tags={"communications", "rfq", "write"})
async def delete_rfq(rfq_id: str, confirm: bool = False) -> dict[str, Any]:
    """Delete an RFQ. Requires KALSHI_ENABLE_TRADING=true and confirm=true."""
    kalshi = client()
    require_trading_enabled(kalshi, "delete an RFQ", confirm)

    return await kalshi.delete(f"/communications/rfqs/{rfq_id}")


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
