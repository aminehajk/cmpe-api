#
# Module for the Pydantic schema for Terraform pagination and pagination links
#

from pydantic import AnyUrl, BaseModel, Field


class Pagination(BaseModel):
    """
    Schema model describing a Terraform pagination with attributes :
        - current-page : current page of the pagination
        - page-size : size of each page
        - prev-page : number of the previous page
        - next-page : number of the next page
        - total-pages : total number of pages of the pagination
        - total-count : total element of element in the pagination
    """

    current_page: int | None = Field(alias="current-page", description="Current page of the pagination", default=None)
    page_size: int | None = Field(alias="page-size", description="Size of each page of the pagination", default=None)
    prev_page: int | None = Field(alias="prev-page", description="Number of the previous page", default=None)
    next_page: int | None = Field(alias="next-page", description="Number of the next page", default=None)
    total_pages: int | None = Field(
        alias="total-pages", description="Total number of pages of the pagination", default=None
    )
    total_count: int | None = Field(
        alias="total-count", description="Total element of element in the pagination", default=None
    )


class PaginationLinks(BaseModel):
    """
    Schema model describing a Terraform pagination links with attributes :
        - self : link to the current page of the pagination
        - first : link to the first page of the pagination
        - prev : link to the previous page of the pagination
        - next : link to the next page of the pagination
        - last : link to the last page of the pagination
    """

    current: AnyUrl | None = Field(alias="self", description="Link to the current page of the pagination", default=None)
    first: AnyUrl | None = Field(description="Link to the first page of the pagination", default=None)
    prev: AnyUrl | None = Field(description="Link to the previous page of the pagination", default=None)
    next: AnyUrl | None = Field(description="Link to the next page of the pagination", default=None)
    last: AnyUrl | None = Field(description="Link to the last page of the pagination", default=None)
