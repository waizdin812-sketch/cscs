// Local reference build. Install only in a disposable copy of the original game.
#include <amxmodx>
#include <fakemeta>
#include <fun>
#include <cstrike>
native nst_get_user_hand(id);
native nst_get_user_sex(id);
new trace_file, sample_run, Float:start_time;
public plugin_init() {
    register_plugin("Local visual reference","2","CSCS");
    register_clcmd("ref_mark","mark");
    register_clcmd("ref_stock","stock");
    register_forward(FM_PlayerPostThink, "frame_after_player", 1);
    set_task(0.1, "poll_commands", 0, "", 0, "b");
    trace_file = fopen("cscs-trace.csv","wt");
    if (trace_file) fprintf(trace_file,"run,t,world_t,buttons,x,y,z,vx,vy,vz,ground,eye,anim,weapon,clip,reserve,punch,team,cash,buyzone,hp,armor,model,fov^n");
    register_clcmd("ref_state","report_pose");
    register_clcmd("ref_rifle","rifle");
    register_clcmd("ref_pose","pose");
}
public rifle(id) {
    if (is_user_alive(id)) {
        give_item(id, "weapon_m4a1");
        engclient_cmd(id, "weapon_m4a1");
    }
}
public pose(id) {
    new Float:pos[3] = {816.0,1488.0,-468.0};
    new Float:angles[3] = {0.0,255.0,0.0};
    engfunc(EngFunc_SetOrigin, id, pos);
    set_pev(id, pev_v_angle, angles);
    set_pev(id, pev_angles, angles);
    set_pev(id, pev_fixangle, 1);
}
public report_pose(id) {
    new model[64], vm[128], Float:pos[3],Float:angles[3],Float:eye[3];
    cs_get_user_model(id,model,63);
    pev(id,pev_viewmodel2,vm,127);
    pev(id,pev_origin,pos);
    pev(id,pev_v_angle,angles);
    pev(id,pev_view_ofs,eye);
    server_print("REF active=%d model=%s hand=%d sex=%d view=%s anim=%d origin=%.1f %.1f %.1f eye=%.1f yaw=%.1f pitch=%.1f", is_user_alive(id), model,nst_get_user_hand(id),nst_get_user_sex(id),vm,pev(id,pev_weaponanim),pos[0],pos[1],pos[2],eye[2],angles[1],angles[0]);
}

// Read local fixture commands from the isolated listen server's game directory.
public poll_commands() {
    if (!is_user_connected(1) || !file_exists("cscs-command.cfg")) return;
    new file = fopen("cscs-command.cfg", "rt"), command[255];
    if (!file) return;
    while (!feof(file)) {
        fgets(file, command, charsmax(command));
        trim(command);
        if (command[0]) client_cmd(1, "%s", command);
    }
    fclose(file);
    delete_file("cscs-command.cfg");
}

public stock(id) {
    new entity = engfunc(EngFunc_FindEntityByString, -1, "classname", "weapon_m4a1");
    while (pev_valid(entity)) {
        if (pev(entity, pev_owner) == id) {
            cs_set_weapon_ammo(entity, 30);
            cs_set_user_bpammo(id, CSW_M4A1, 90);
            break;
        }
        entity = engfunc(EngFunc_FindEntityByString, entity, "classname", "weapon_m4a1");
    }
}

public mark(id) {
    new number[16]; read_argv(1, number, charsmax(number));
    sample_run = str_to_num(number);
    start_time = get_gametime();
    if (trace_file) {
        fclose(trace_file);
        trace_file = fopen("cscs-trace.csv", "at");
    }
}

public frame_after_player(id) {
    if (id != 1 || !trace_file || !sample_run || !is_user_alive(id)) return;
    new Float:pos[3], Float:vel[3], Float:eye[3], Float:punch[3], clip, reserve, model[32];
    pev(id, pev_origin, pos);
    pev(id, pev_velocity, vel);
    pev(id, pev_view_ofs, eye);
    pev(id, pev_punchangle, punch);
    cs_get_user_model(id, model, charsmax(model));
    new weapon = get_user_weapon(id, clip, reserve);
    fprintf(trace_file, "%d,%.4f,%.4f,%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%.3f,%d,%d,%d,%d,%.3f,%d,%d,%d,%d,%d,%s,%d^n",
        sample_run, get_gametime()-start_time, get_gametime(), pev(id, pev_button), pos[0],pos[1],pos[2],vel[0],vel[1],vel[2],
        (pev(id, pev_flags) & FL_ONGROUND) != 0, eye[2], pev(id, pev_weaponanim), weapon, clip, reserve, punch[0],
        _:cs_get_user_team(id), cs_get_user_money(id), cs_get_user_buyzone(id), get_user_health(id), get_user_armor(id), model, cs_get_user_zoom(id));
}

public plugin_end() {
    if (trace_file) fclose(trace_file);
}
