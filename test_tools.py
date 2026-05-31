from tools import web_search

result = web_search.invoke(
    {"query": "latest AI breakthroughs"}
)

print(result)