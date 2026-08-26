<!-- Auto-generated report -->
# FastAPI Path Operation Registration - Exact Slices

*RepoId*: **18**  
Path operation decorators (get, post, etc.) map to .api_route() which calls .add_api_route():

- **APIRouter** (astapi\routing.py)
  - dd_api_route(...)  â€" lines around **960**
  - pi_route(...)      â€" lines around **1042**
  - HTTP verb helpers (get, post, \.\.\.) â€" see slices

- **FastAPI app** (astapi\applications.py)
  - FastAPI.add_api_route(...) delegates to self.router.add_api_route(...) â€" lines around **1168**
  - FastAPI.api_route(...) decorator that calls self.router.add_api_route(...) â€" lines around **1225**
  - HTTP verb helpers (get, post, \.\.\.) â€" see slices

## Exact Slices

#### Pattern: `def add_api_route\(`
``text

``
``text
### C:\Users\shrey\OneDrive\Desktop\ai-code-analyst\data\repos\repo_18\fastapi\routing.py : line 960  (/def add_api_route\(/)
``
``text
   945:         name: Optional[str] = None,
``
``text
   946:         include_in_schema: bool = True,
``
``text
   947:     ) -> Callable[[DecoratedCallable], DecoratedCallable]:
``
``text
   948:         def decorator(func: DecoratedCallable) -> DecoratedCallable:
``
``text
   949:             self.add_route(
``
``text
   950:                 path,
``
``text
   951:                 func,
``
``text
   952:                 methods=methods,
``
``text
   953:                 name=name,
``
``text
   954:                 include_in_schema=include_in_schema,
``
``text
   955:             )
``
``text
   956:             return func
``
``text
   957: 
``
``text
   958:         return decorator
``
``text
   959: 
``
``text
   960:     def add_api_route(
``
``text
   961:         self,
``
``text
   962:         path: str,
``
``text
   963:         endpoint: Callable[..., Any],
``
``text
   964:         *,
``
``text
   965:         response_model: Any = Default(None),
``
``text
   966:         status_code: Optional[int] = None,
``
``text
   967:         tags: Optional[List[Union[str, Enum]]] = None,
``
``text
   968:         dependencies: Optional[Sequence[params.Depends]] = None,
``
``text
   969:         summary: Optional[str] = None,
``
``text
   970:         description: Optional[str] = None,
``
``text
   971:         response_description: str = "Successful Response",
``
``text
   972:         responses: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
``
``text
   973:         deprecated: Optional[bool] = None,
``
``text
   974:         methods: Optional[Union[Set[str], List[str]]] = None,
``
``text
   975:         operation_id: Optional[str] = None,
``
``text
   976:         response_model_include: Optional[IncEx] = None,
``
``text
   977:         response_model_exclude: Optional[IncEx] = None,
``
``text
   978:         response_model_by_alias: bool = True,
``
``text
   979:         response_model_exclude_unset: bool = False,
``
``text
   980:         response_model_exclude_defaults: bool = False,
``
``text
   981:         response_model_exclude_none: bool = False,
``
``text
   982:         include_in_schema: bool = True,
``
``text
   983:         response_class: Union[Type[Response], DefaultPlaceholder] = Default(
``
``text
   984:             JSONResponse
``
``text
   985:         ),
``
``text

``
``text
### C:\Users\shrey\OneDrive\Desktop\ai-code-analyst\data\repos\repo_18\fastapi\applications.py : line 1136  (/def add_api_route\(/)
``
``text
  1121: 
``
``text
  1122:             async def redoc_html(req: Request) -> HTMLResponse:
``
``text
  1123:                 root_path = req.scope.get("root_path", "").rstrip("/")
``
``text
  1124:                 openapi_url = root_path + self.openapi_url
``
``text
  1125:                 return get_redoc_html(
``
``text
  1126:                     openapi_url=openapi_url, title=f"{self.title} - ReDoc"
``
``text
  1127:                 )
``
``text
  1128: 
``
``text
  1129:             self.add_route(self.redoc_url, redoc_html, include_in_schema=False)
``
``text
  1130: 
``
``text
  1131:     async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
``
``text
  1132:         if self.root_path:
``
``text
  1133:             scope["root_path"] = self.root_path
``
``text
  1134:         await super().__call__(scope, receive, send)
``
``text
  1135: 
``
``text
  1136:     def add_api_route(
``
``text
  1137:         self,
``
``text
  1138:         path: str,
``
``text
  1139:         endpoint: Callable[..., Any],
``
``text
  1140:         *,
``
``text
  1141:         response_model: Any = Default(None),
``
``text
  1142:         status_code: Optional[int] = None,
``
``text
  1143:         tags: Optional[List[Union[str, Enum]]] = None,
``
``text
  1144:         dependencies: Optional[Sequence[Depends]] = None,
``
``text
  1145:         summary: Optional[str] = None,
``
``text
  1146:         description: Optional[str] = None,
``
``text
  1147:         response_description: str = "Successful Response",
``
``text
  1148:         responses: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
``
``text
  1149:         deprecated: Optional[bool] = None,
``
``text
  1150:         methods: Optional[List[str]] = None,
``
``text
  1151:         operation_id: Optional[str] = None,
``
``text
  1152:         response_model_include: Optional[IncEx] = None,
``
``text
  1153:         response_model_exclude: Optional[IncEx] = None,
``
``text
  1154:         response_model_by_alias: bool = True,
``
``text
  1155:         response_model_exclude_unset: bool = False,
``
``text
  1156:         response_model_exclude_defaults: bool = False,
``
``text
  1157:         response_model_exclude_none: bool = False,
``
``text
  1158:         include_in_schema: bool = True,
``
``text
  1159:         response_class: Union[Type[Response], DefaultPlaceholder] = Default(
``
``text
  1160:             JSONResponse
``
``text
  1161:         ),
``

#### Pattern: `def api_route\(`
``text

``
``text
### C:\Users\shrey\OneDrive\Desktop\ai-code-analyst\data\repos\repo_18\fastapi\routing.py : line 1042  (/def api_route\(/)
``
``text
  1027:             response_model_exclude=response_model_exclude,
``
``text
  1028:             response_model_by_alias=response_model_by_alias,
``
``text
  1029:             response_model_exclude_unset=response_model_exclude_unset,
``
``text
  1030:             response_model_exclude_defaults=response_model_exclude_defaults,
``
``text
  1031:             response_model_exclude_none=response_model_exclude_none,
``
``text
  1032:             include_in_schema=include_in_schema and self.include_in_schema,
``
``text
  1033:             response_class=current_response_class,
``
``text
  1034:             name=name,
``
``text
  1035:             dependency_overrides_provider=self.dependency_overrides_provider,
``
``text
  1036:             callbacks=current_callbacks,
``
``text
  1037:             openapi_extra=openapi_extra,
``
``text
  1038:             generate_unique_id_function=current_generate_unique_id,
``
``text
  1039:         )
``
``text
  1040:         self.routes.append(route)
``
``text
  1041: 
``
``text
  1042:     def api_route(
``
``text
  1043:         self,
``
``text
  1044:         path: str,
``
``text
  1045:         *,
``
``text
  1046:         response_model: Any = Default(None),
``
``text
  1047:         status_code: Optional[int] = None,
``
``text
  1048:         tags: Optional[List[Union[str, Enum]]] = None,
``
``text
  1049:         dependencies: Optional[Sequence[params.Depends]] = None,
``
``text
  1050:         summary: Optional[str] = None,
``
``text
  1051:         description: Optional[str] = None,
``
``text
  1052:         response_description: str = "Successful Response",
``
``text
  1053:         responses: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
``
``text
  1054:         deprecated: Optional[bool] = None,
``
``text
  1055:         methods: Optional[List[str]] = None,
``
``text
  1056:         operation_id: Optional[str] = None,
``
``text
  1057:         response_model_include: Optional[IncEx] = None,
``
``text
  1058:         response_model_exclude: Optional[IncEx] = None,
``
``text
  1059:         response_model_by_alias: bool = True,
``
``text
  1060:         response_model_exclude_unset: bool = False,
``
``text
  1061:         response_model_exclude_defaults: bool = False,
``
``text
  1062:         response_model_exclude_none: bool = False,
``
``text
  1063:         include_in_schema: bool = True,
``
``text
  1064:         response_class: Type[Response] = Default(JSONResponse),
``
``text
  1065:         name: Optional[str] = None,
``
``text
  1066:         callbacks: Optional[List[BaseRoute]] = None,
``
``text
  1067:         openapi_extra: Optional[Dict[str, Any]] = None,
``
``text

``
``text
### C:\Users\shrey\OneDrive\Desktop\ai-code-analyst\data\repos\repo_18\fastapi\applications.py : line 1195  (/def api_route\(/)
``
``text
  1180:             methods=methods,
``
``text
  1181:             operation_id=operation_id,
``
``text
  1182:             response_model_include=response_model_include,
``
``text
  1183:             response_model_exclude=response_model_exclude,
``
``text
  1184:             response_model_by_alias=response_model_by_alias,
``
``text
  1185:             response_model_exclude_unset=response_model_exclude_unset,
``
``text
  1186:             response_model_exclude_defaults=response_model_exclude_defaults,
``
``text
  1187:             response_model_exclude_none=response_model_exclude_none,
``
``text
  1188:             include_in_schema=include_in_schema,
``
``text
  1189:             response_class=response_class,
``
``text
  1190:             name=name,
``
``text
  1191:             openapi_extra=openapi_extra,
``
``text
  1192:             generate_unique_id_function=generate_unique_id_function,
``
``text
  1193:         )
``
``text
  1194: 
``
``text
  1195:     def api_route(
``
``text
  1196:         self,
``
``text
  1197:         path: str,
``
``text
  1198:         *,
``
``text
  1199:         response_model: Any = Default(None),
``
``text
  1200:         status_code: Optional[int] = None,
``
``text
  1201:         tags: Optional[List[Union[str, Enum]]] = None,
``
``text
  1202:         dependencies: Optional[Sequence[Depends]] = None,
``
``text
  1203:         summary: Optional[str] = None,
``
``text
  1204:         description: Optional[str] = None,
``
``text
  1205:         response_description: str = "Successful Response",
``
``text
  1206:         responses: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
``
``text
  1207:         deprecated: Optional[bool] = None,
``
``text
  1208:         methods: Optional[List[str]] = None,
``
``text
  1209:         operation_id: Optional[str] = None,
``
``text
  1210:         response_model_include: Optional[IncEx] = None,
``
``text
  1211:         response_model_exclude: Optional[IncEx] = None,
``
``text
  1212:         response_model_by_alias: bool = True,
``
``text
  1213:         response_model_exclude_unset: bool = False,
``
``text
  1214:         response_model_exclude_defaults: bool = False,
``
``text
  1215:         response_model_exclude_none: bool = False,
``
``text
  1216:         include_in_schema: bool = True,
``
``text
  1217:         response_class: Type[Response] = Default(JSONResponse),
``
``text
  1218:         name: Optional[str] = None,
``
``text
  1219:         openapi_extra: Optional[Dict[str, Any]] = None,
``
``text
  1220:         generate_unique_id_function: Callable[[routing.APIRoute], str] = Default(
``

#### Pattern: `def include_router\(`
``text

``
``text
### C:\Users\shrey\OneDrive\Desktop\ai-code-analyst\data\repos\repo_18\fastapi\routing.py : line 1201  (/def include_router\(/)
``
``text
  1186:                 path, func, name=name, dependencies=dependencies
``
``text
  1187:             )
``
``text
  1188:             return func
``
``text
  1189: 
``
``text
  1190:         return decorator
``
``text
  1191: 
``
``text
  1192:     def websocket_route(
``
``text
  1193:         self, path: str, name: Union[str, None] = None
``
``text
  1194:     ) -> Callable[[DecoratedCallable], DecoratedCallable]:
``
``text
  1195:         def decorator(func: DecoratedCallable) -> DecoratedCallable:
``
``text
  1196:             self.add_websocket_route(path, func, name=name)
``
``text
  1197:             return func
``
``text
  1198: 
``
``text
  1199:         return decorator
``
``text
  1200: 
``
``text
  1201:     def include_router(
``
``text
  1202:         self,
``
``text
  1203:         router: Annotated["APIRouter", Doc("The `APIRouter` to include.")],
``
``text
  1204:         *,
``
``text
  1205:         prefix: Annotated[str, Doc("An optional path prefix for the router.")] = "",
``
``text
  1206:         tags: Annotated[
``
``text
  1207:             Optional[List[Union[str, Enum]]],
``
``text
  1208:             Doc(
``
``text
  1209:                 """
``
``text
  1210:                 A list of tags to be applied to all the *path operations* in this
``
``text
  1211:                 router.
``
``text
  1212: 
``
``text
  1213:                 It will be added to the generated OpenAPI (e.g. visible at `/docs`).
``
``text
  1214: 
``
``text
  1215:                 Read more about it in the
``
``text
  1216:                 [FastAPI docs for Path Operation Configuration](https://fastapi.tiangolo.com/tutorial/path-operation-configuration/).
``
``text
  1217:                 """
``
``text
  1218:             ),
``
``text
  1219:         ] = None,
``
``text
  1220:         dependencies: Annotated[
``
``text
  1221:             Optional[Sequence[params.Depends]],
``
``text
  1222:             Doc(
``
``text
  1223:                 """
``
``text
  1224:                 A list of dependencies (using `Depends()`) to be applied to all the
``
``text
  1225:                 *path operations* in this router.
``
``text
  1226: 
``
``text

``
``text
### C:\Users\shrey\OneDrive\Desktop\ai-code-analyst\data\repos\repo_18\fastapi\applications.py : line 1335  (/def include_router\(/)
``
``text
  1320:                 await websocket.send_text(f"Message text was: {data}")
``
``text
  1321:         ```
``
``text
  1322:         """
``
``text
  1323: 
``
``text
  1324:         def decorator(func: DecoratedCallable) -> DecoratedCallable:
``
``text
  1325:             self.add_api_websocket_route(
``
``text
  1326:                 path,
``
``text
  1327:                 func,
``
``text
  1328:                 name=name,
``
``text
  1329:                 dependencies=dependencies,
``
``text
  1330:             )
``
``text
  1331:             return func
``
``text
  1332: 
``
``text
  1333:         return decorator
``
``text
  1334: 
``
``text
  1335:     def include_router(
``
``text
  1336:         self,
``
``text
  1337:         router: Annotated[routing.APIRouter, Doc("The `APIRouter` to include.")],
``
``text
  1338:         *,
``
``text
  1339:         prefix: Annotated[str, Doc("An optional path prefix for the router.")] = "",
``
``text
  1340:         tags: Annotated[
``
``text
  1341:             Optional[List[Union[str, Enum]]],
``
``text
  1342:             Doc(
``
``text
  1343:                 """
``
``text
  1344:                 A list of tags to be applied to all the *path operations* in this
``
``text
  1345:                 router.
``
``text
  1346: 
``
``text
  1347:                 It will be added to the generated OpenAPI (e.g. visible at `/docs`).
``
``text
  1348: 
``
``text
  1349:                 Read more about it in the
``
``text
  1350:                 [FastAPI docs for Path Operation Configuration](https://fastapi.tiangolo.com/tutorial/path-operation-configuration/).
``
``text
  1351:                 """
``
``text
  1352:             ),
``
``text
  1353:         ] = None,
``
``text
  1354:         dependencies: Annotated[
``
``text
  1355:             Optional[Sequence[Depends]],
``
``text
  1356:             Doc(
``
``text
  1357:                 """
``
``text
  1358:                 A list of dependencies (using `Depends()`) to be applied to all the
``
``text
  1359:                 *path operations* in this router.
``
``text
  1360: 
``

#### Pattern: `def get\(`
``text

``
``text
### C:\Users\shrey\OneDrive\Desktop\ai-code-analyst\data\repos\repo_18\fastapi\routing.py : line 1445  (/def get\(/)
``
``text
  1430:                     name=route.name,
``
``text
  1431:                 )
``
``text
  1432:             elif isinstance(route, routing.WebSocketRoute):
``
``text
  1433:                 self.add_websocket_route(
``
``text
  1434:                     prefix + route.path, route.endpoint, name=route.name
``
``text
  1435:                 )
``
``text
  1436:         for handler in router.on_startup:
``
``text
  1437:             self.add_event_handler("startup", handler)
``
``text
  1438:         for handler in router.on_shutdown:
``
``text
  1439:             self.add_event_handler("shutdown", handler)
``
``text
  1440:         self.lifespan_context = _merge_lifespan_context(
``
``text
  1441:             self.lifespan_context,
``
``text
  1442:             router.lifespan_context,
``
``text
  1443:         )
``
``text
  1444: 
``
``text
  1445:     def get(
``
``text
  1446:         self,
``
``text
  1447:         path: Annotated[
``
``text
  1448:             str,
``
``text
  1449:             Doc(
``
``text
  1450:                 """
``
``text
  1451:                 The URL path to be used for this *path operation*.
``
``text
  1452: 
``
``text
  1453:                 For example, in `http://example.com/items`, the path is `/items`.
``
``text
  1454:                 """
``
``text
  1455:             ),
``
``text
  1456:         ],
``
``text
  1457:         *,
``
``text
  1458:         response_model: Annotated[
``
``text
  1459:             Any,
``
``text
  1460:             Doc(
``
``text
  1461:                 """
``
``text
  1462:                 The type to use for the response.
``
``text
  1463: 
``
``text
  1464:                 It could be any valid Pydantic *field* type. So, it doesn't have to
``
``text
  1465:                 be a Pydantic model, it could be other things, like a `list`, `dict`,
``
``text
  1466:                 etc.
``
``text
  1467: 
``
``text
  1468:                 It will be used for:
``
``text
  1469: 
``
``text
  1470:                 * Documentation: the generated OpenAPI (and the UI at `/docs`) will
``
``text

``
``text
### C:\Users\shrey\OneDrive\Desktop\ai-code-analyst\data\repos\repo_18\fastapi\applications.py : line 1540  (/def get\(/)
``
``text
  1525:         ```
``
``text
  1526:         """
``
``text
  1527:         self.router.include_router(
``
``text
  1528:             router,
``
``text
  1529:             prefix=prefix,
``
``text
  1530:             tags=tags,
``
``text
  1531:             dependencies=dependencies,
``
``text
  1532:             responses=responses,
``
``text
  1533:             deprecated=deprecated,
``
``text
  1534:             include_in_schema=include_in_schema,
``
``text
  1535:             default_response_class=default_response_class,
``
``text
  1536:             callbacks=callbacks,
``
``text
  1537:             generate_unique_id_function=generate_unique_id_function,
``
``text
  1538:         )
``
``text
  1539: 
``
``text
  1540:     def get(
``
``text
  1541:         self,
``
``text
  1542:         path: Annotated[
``
``text
  1543:             str,
``
``text
  1544:             Doc(
``
``text
  1545:                 """
``
``text
  1546:                 The URL path to be used for this *path operation*.
``
``text
  1547: 
``
``text
  1548:                 For example, in `http://example.com/items`, the path is `/items`.
``
``text
  1549:                 """
``
``text
  1550:             ),
``
``text
  1551:         ],
``
``text
  1552:         *,
``
``text
  1553:         response_model: Annotated[
``
``text
  1554:             Any,
``
``text
  1555:             Doc(
``
``text
  1556:                 """
``
``text
  1557:                 The type to use for the response.
``
``text
  1558: 
``
``text
  1559:                 It could be any valid Pydantic *field* type. So, it doesn't have to
``
``text
  1560:                 be a Pydantic model, it could be other things, like a `list`, `dict`,
``
``text
  1561:                 etc.
``
``text
  1562: 
``
``text
  1563:                 It will be used for:
``
``text
  1564: 
``
``text
  1565:                 * Documentation: the generated OpenAPI (and the UI at `/docs`) will
``

#### Pattern: `def post\(`
``text

``
``text
### C:\Users\shrey\OneDrive\Desktop\ai-code-analyst\data\repos\repo_18\fastapi\routing.py : line 2204  (/def post\(/)
``
``text
  2189:             operation_id=operation_id,
``
``text
  2190:             response_model_include=response_model_include,
``
``text
  2191:             response_model_exclude=response_model_exclude,
``
``text
  2192:             response_model_by_alias=response_model_by_alias,
``
``text
  2193:             response_model_exclude_unset=response_model_exclude_unset,
``
``text
  2194:             response_model_exclude_defaults=response_model_exclude_defaults,
``
``text
  2195:             response_model_exclude_none=response_model_exclude_none,
``
``text
  2196:             include_in_schema=include_in_schema,
``
``text
  2197:             response_class=response_class,
``
``text
  2198:             name=name,
``
``text
  2199:             callbacks=callbacks,
``
``text
  2200:             openapi_extra=openapi_extra,
``
``text
  2201:             generate_unique_id_function=generate_unique_id_function,
``
``text
  2202:         )
``
``text
  2203: 
``
``text
  2204:     def post(
``
``text
  2205:         self,
``
``text
  2206:         path: Annotated[
``
``text
  2207:             str,
``
``text
  2208:             Doc(
``
``text
  2209:                 """
``
``text
  2210:                 The URL path to be used for this *path operation*.
``
``text
  2211: 
``
``text
  2212:                 For example, in `http://example.com/items`, the path is `/items`.
``
``text
  2213:                 """
``
``text
  2214:             ),
``
``text
  2215:         ],
``
``text
  2216:         *,
``
``text
  2217:         response_model: Annotated[
``
``text
  2218:             Any,
``
``text
  2219:             Doc(
``
``text
  2220:                 """
``
``text
  2221:                 The type to use for the response.
``
``text
  2222: 
``
``text
  2223:                 It could be any valid Pydantic *field* type. So, it doesn't have to
``
``text
  2224:                 be a Pydantic model, it could be other things, like a `list`, `dict`,
``
``text
  2225:                 etc.
``
``text
  2226: 
``
``text
  2227:                 It will be used for:
``
``text
  2228: 
``
``text
  2229:                 * Documentation: the generated OpenAPI (and the UI at `/docs`) will
``
``text

``
``text
### C:\Users\shrey\OneDrive\Desktop\ai-code-analyst\data\repos\repo_18\fastapi\applications.py : line 2291  (/def post\(/)
``
``text
  2276:             operation_id=operation_id,
``
``text
  2277:             response_model_include=response_model_include,
``
``text
  2278:             response_model_exclude=response_model_exclude,
``
``text
  2279:             response_model_by_alias=response_model_by_alias,
``
``text
  2280:             response_model_exclude_unset=response_model_exclude_unset,
``
``text
  2281:             response_model_exclude_defaults=response_model_exclude_defaults,
``
``text
  2282:             response_model_exclude_none=response_model_exclude_none,
``
``text
  2283:             include_in_schema=include_in_schema,
``
``text
  2284:             response_class=response_class,
``
``text
  2285:             name=name,
``
``text
  2286:             callbacks=callbacks,
``
``text
  2287:             openapi_extra=openapi_extra,
``
``text
  2288:             generate_unique_id_function=generate_unique_id_function,
``
``text
  2289:         )
``
``text
  2290: 
``
``text
  2291:     def post(
``
``text
  2292:         self,
``
``text
  2293:         path: Annotated[
``
``text
  2294:             str,
``
``text
  2295:             Doc(
``
``text
  2296:                 """
``
``text
  2297:                 The URL path to be used for this *path operation*.
``
``text
  2298: 
``
``text
  2299:                 For example, in `http://example.com/items`, the path is `/items`.
``
``text
  2300:                 """
``
``text
  2301:             ),
``
``text
  2302:         ],
``
``text
  2303:         *,
``
``text
  2304:         response_model: Annotated[
``
``text
  2305:             Any,
``
``text
  2306:             Doc(
``
``text
  2307:                 """
``
``text
  2308:                 The type to use for the response.
``
``text
  2309: 
``
``text
  2310:                 It could be any valid Pydantic *field* type. So, it doesn't have to
``
``text
  2311:                 be a Pydantic model, it could be other things, like a `list`, `dict`,
``
``text
  2312:                 etc.
``
``text
  2313: 
``
``text
  2314:                 It will be used for:
``
``text
  2315: 
``
``text
  2316:                 * Documentation: the generated OpenAPI (and the UI at `/docs`) will
``
