from .auth import authenticate_user, authenticate_by_pin
from .depot import create_depot, get_depot, search_depots, update_depot, delete_depot
from .couloir import create_couloir, get_couloir, search_couloirs, update_couloir, delete_couloir, generate_next_couloir_name, create_multiple_couloirs
from .rack import create_rack, get_rack, search_racks, update_rack, delete_rack, get_racks_by_couloir, create_multiple_racks
from .emplacement import create_emplacement, get_emplacement, search_emplacements, update_emplacement, delete_emplacement, get_emplacements_by_rack, generate_emplacements_for_rack, update_emplacement_properties, generate_emplacement_qrcode_pdf
from .product import assign_barcode_by_ref, assign_barcodes_batch, generate_barcodes_pdf, build_pdf_from_labels
