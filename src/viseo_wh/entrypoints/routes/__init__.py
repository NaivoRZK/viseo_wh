from .common import COOKIE_MAX_AGE_ACCESS, COOKIE_MAX_AGE_REFRESH, set_token_cookies, clear_token_cookies, login_required
from .login_route import create_login_route
from .login_pin_route import create_login_pin_route
from .refresh_route import create_refresh_route
from .logout_route import create_logout_route
from .me_route import create_me_route
from .depot_routes import create_depot_routes
from .couloir_routes import create_couloir_routes
from .rack_routes import create_rack_routes
from .emplacement_routes import create_emplacement_routes
from .product_routes import create_product_routes
