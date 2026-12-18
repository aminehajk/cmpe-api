from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class DatabaseSettings(BaseSettings):
    name: str = ""
    host: str = "localhost"
    port: int | None = 5432
    username: str | None = None
    password: str | None = None
    driver: str = "mssql+pyodbc"
    odbc_driver: str = "ODBC Driver 18 for SQL Server"
    echo: bool | None = False
    trust_cert: bool = False

    model_config = SettingsConfigDict(env_prefix="database_", extra="ignore")

    @property
    def url(self) -> URL:
        query = {"driver": self.odbc_driver}
        if self.trust_cert:
            query["TrustServerCertificate"] = "yes"
        return URL.create(
            drivername=self.driver,
            username=self.username,
            password=self.password,
            database=self.name,
            host=self.host,
            port=self.port,
            query=query,
        )
