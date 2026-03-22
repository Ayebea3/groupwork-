# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process  
# use the above to activate the venv in powershell

import uvicorn 
from fastapi import FastAPI 
from pydantic import BaseModel 
from collections import deque  

graph = {} 

app = FastAPI() 

current_location = None 


class Location(BaseModel):
    name:str 

class Connection(BaseModel):
    loc1:str
    loc2:str 

class Pathrequest(BaseModel):
    start: str
    goal: str 

class CurrentLocation(BaseModel):
    location: str

# Home route 
@app.get("/")
def home():
    return{"message":"Campus Navigation API"} 


@app.post("/set_current_location")
def set_current_loaction(loc: CurrentLocation):

    global current_location
    current_location = loc.location 

    return {"current_location": current_location}


@app.post("/add_location") 
def add_location(location: Location):
    if location not in graph:
        graph[location.name] = [] 
        return {"message": f"{location.name} added", 
                "graph":graph} 

@app.post("/connect")
def connect(connection: Connection):

    loc1 = connection.loc1
    loc2 = connection.loc2 

    if loc1 not in graph:
        graph[loc1] = []

    if loc2 not in graph:
        graph[loc2] = [] 

    if loc2 not in graph[loc1]:
        graph[loc1].append(loc2)

    if loc1 not in graph[loc2]:
        graph[loc2].append(loc1)

    return {
        "message": f"{loc1} and {loc2} connected",
        "graph": graph  
    }

# @app.get("/shortest_path")

# BFS shortest path
def bfs(start, goal):

    visited = set()
    queue = deque([[start]])

    while queue:

        path = queue.popleft()
        node = path[-1]

        if node == goal:
            return path

        if node not in visited:

            visited.add(node)

            for neighbor in graph.get(node, []):

                new_path = list(path)
                new_path.append(neighbor)

                queue.append(new_path)

    return []


# Shortest path endpoint
@app.post("/shortest_path")
def bfs(start, goal):

    visited = set()
    queue = deque([[start]])

    while queue:

        path = queue.popleft()
        node = path[-1]

        if node == goal:
            return path

        if node not in visited:

            visited.add(node)

            for neighbor in graph.get(node, []):

                new_path = list(path)
                new_path.append(neighbor)

                queue.append(new_path)

    return []

@app.post("/shortest_path")
def shortest_path(request: Pathrequest):

    start = request.start
    goal = request.goal

    path = bfs(start, goal)

    return {"shortest_path": path}


# Display reachable locations
@app.get("/reachable_locations")
def reachable_locations(start: str):

    visited = set()
    queue = [start]

    while queue:

        node = queue.pop(0)

        if node not in visited:

            visited.add(node)
            queue.extend(graph.get(node, []))

    return {"reachable_locations": list(visited)}



# if __name__ == "__main__":
#     uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)