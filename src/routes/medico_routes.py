from flask import Blueprint, request, jsonify, make_response
from ..repositories.medico_repository import MedicoRepository
from ..repositories.horarios_medicos_repository import HorariosMedicosRepository
from ..repositories.medicos_especialidades_repository import MedicosEspecialidadesRepository
from ..repositories.horario_repository import HorarioRepository
from ..services.cloudinary_service import cloudinary_service
from ..utils.horario_utils import validar_solapamiento_horarios_medico

medico_bp = Blueprint("medico_bp", __name__)
repo = MedicoRepository()
horarios_medicos_repo = HorariosMedicosRepository()
medicos_especialidades_repo = MedicosEspecialidadesRepository()
horario_repo = HorarioRepository()


@medico_bp.route("/", methods=["GET"])
def list_medicos():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 10))
    filters = {}
    for k, v in request.args.items():
        if k in ("page", "per_page"):
            continue
        filters[k] = v
    items = repo.get_all(page=page, per_page=per_page, filters=filters or None)
    
    total = repo.count(filters=filters or None)
    pages = (total + per_page - 1) // per_page
    
    return jsonify({
        "items": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages
    })


@medico_bp.route("/<int:entity_id>", methods=["GET"])
def get_medico(entity_id: int):
    row = repo.get_by_id(entity_id)
    if row is None:
        return make_response(jsonify({"error": "not found"}), 404)
    return jsonify(row)


@medico_bp.route("/", methods=["POST"])
def create_medico():
    try:
        data = request.get_json() or {}
        
        especialidades = data.pop('especialidades', [])
        horarios_data = data.pop('horarios', [])
        new_medico_id = repo.create(data)
        if especialidades:
            medicos_especialidades_repo.add_many(new_medico_id, especialidades)

        if horarios_data:
            for horario in horarios_data:
                error = validar_solapamiento_horarios_medico(new_medico_id, horario, [])
                if error:
                    return make_response(jsonify({"error": f"Horario inválido: {error}"}), 400)
            
            horario_ids = []
            for horario in horarios_data:
                horario_id = horario_repo.create(horario)
                horario_ids.append(horario_id)
            
            if horario_ids:
                horarios_medicos_repo.add_many(new_medico_id, horario_ids)
        
        return jsonify({"id": new_medico_id}), 201
        
    except Exception as e:
        return make_response(jsonify({"error": str(e)}), 500)


@medico_bp.route("/<int:entity_id>", methods=["PUT"])
def update_medico(entity_id: int):
    try:
        data = request.get_json() or {}
        
        especialidades = data.pop('especialidades', [])
        horarios_data = data.pop('horarios', [])
        
        cnt = repo.update(entity_id, data)
        if cnt == 0:
            return make_response(jsonify({"error": "Médico no encontrado"}), 404)
        
        if especialidades is not None:
            current_especialidades = medicos_especialidades_repo.list_associations_for_medico(entity_id)
            current_ids = {assoc.id_especialidad for assoc in current_especialidades}
            new_ids = set(especialidades)
            to_remove = current_ids - new_ids
            to_add = new_ids - current_ids
            
            if to_remove:
                medicos_especialidades_repo.remove_many(entity_id, list(to_remove))
            if to_add:
                medicos_especialidades_repo.add_many(entity_id, list(to_add))
        
        if horarios_data is not None:
            horarios_existentes = horarios_medicos_repo.list_horarios_for_medico(entity_id)
            
            new_horario_ids = []
            for horario in horarios_data:
                horario_id = horario.pop('id_horario', None)
                
                excluir_id = horario_id if horario_id else None
                error = validar_solapamiento_horarios_medico(entity_id, horario, horarios_existentes, excluir_id)
                if error:
                    return make_response(jsonify({"error": f"Horario inválido: {error}"}), 400)
                
                if horario_id:
                    horario_repo.update(horario_id, horario)
                    new_horario_ids.append(horario_id)
                else:
                    new_id = horario_repo.create(horario)
                    new_horario_ids.append(new_id)
            
            current_associations = horarios_medicos_repo.list_associations_for_medico(entity_id)
            current_ids = {assoc.id_horario for assoc in current_associations}
            to_remove = current_ids - set(new_horario_ids)
            
            if to_remove:
                horarios_medicos_repo.remove_many(entity_id, list(to_remove))
            if new_horario_ids:
                existing_links = {assoc.id_horario for assoc in current_associations}
                to_add = [hid for hid in new_horario_ids if hid not in existing_links]
                if to_add:
                    horarios_medicos_repo.add_many(entity_id, to_add)
        
        return jsonify({"updated": cnt}), 200
        
    except Exception as e:
        return make_response(jsonify({"error": str(e)}), 500)


@medico_bp.route("/<int:entity_id>", methods=["DELETE"])
def delete_medico(entity_id: int):
    cnt = repo.delete(entity_id)
    return jsonify({"deleted": cnt})


@medico_bp.route("/<int:entity_id>/horarios", methods=["GET"])
def get_medico_horarios(entity_id: int):
    """Get all horarios for a specific medico"""
    horarios = horarios_medicos_repo.list_horarios_for_medico(entity_id)
    return jsonify(horarios)


@medico_bp.route("/<int:entity_id>/foto", methods=["POST"])
def upload_medico_foto(entity_id: int):
    try:
        medico = repo.get_by_id(entity_id)
        if not medico:
            return make_response(jsonify({"error": "Médico no encontrado"}), 404)
        
        if 'foto' not in request.files:
            return make_response(jsonify({"error": "No se envió ningún archivo"}), 400)
        
        file = request.files['foto']
        
        if file.filename == '':
            return make_response(jsonify({"error": "Archivo sin nombre"}), 400)
        
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
        file_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
        if file_ext not in allowed_extensions:
            return make_response(
                jsonify({"error": f"Formato no permitido. Use: {', '.join(allowed_extensions)}"}), 
                400
            )
        
        if medico.get('img_url'):
            old_public_id = cloudinary_service.extract_public_id_from_url(medico['img_url'])
            if old_public_id:
                cloudinary_service.delete_image(old_public_id)
        
        file_content = file.read()
        public_id = f"medico_{entity_id}"
        
        result = cloudinary_service.upload_image(
            file_content=file_content,
            folder="medicos",
            public_id=public_id
        )
        
        repo.update(entity_id, {"img_url": result["url"]})
        
        return jsonify({
            "message": "Foto subida exitosamente",
            "img_url": result["url"],
            "public_id": result["public_id"]
        }), 200
        
    except Exception as e:
        return make_response(jsonify({"error": f"Error al subir la foto: {str(e)}"}), 500)


@medico_bp.route("/<int:entity_id>/foto", methods=["DELETE"])
def delete_medico_foto(entity_id: int):
    try:
        medico = repo.get_by_id(entity_id)
        if not medico:
            return make_response(jsonify({"error": "Médico no encontrado"}), 404)
        
        if not medico.get('img_url'):
            return make_response(jsonify({"error": "El médico no tiene foto"}), 404)
        
        public_id = cloudinary_service.extract_public_id_from_url(medico['img_url'])
        if public_id:
            cloudinary_service.delete_image(public_id)
        
        repo.update(entity_id, {"img_url": None})
        
        return jsonify({"message": "Foto eliminada exitosamente"}), 200
        
    except Exception as e:
        return make_response(jsonify({"error": f"Error al eliminar la foto: {str(e)}"}), 500)

