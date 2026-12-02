// Local reference build. Install only in a disposable copy of the original game.
#include <amxmodx>
#include <fakemeta>
#include <fun>
#include <cstrike>
native nst_get_user_hand(id);
native nst_get_user_sex(id);
new trace_file, sample_run, Float:start_time;
new sequence_step = -1;
new gait_only;
new const Float:gait_time[] = {0.1,1.85,2.65};
new const gait_input[][] = {"+forward","-forward","ref_mark 0"};
new Float:clock_report;
new forced_attack, forced_victim;
new Float:fixture_until;
new const Float:sequence_time[] = {0.20,0.85,1.65,2.05,2.85,2.90,4.00,4.05,4.80,8.80,9.00,9.08,12.45,12.78,13.10,13.20,13.55,14.65,14.72,15.50,17.10,18.20};
new const sequence_input[][] = {
    "+forward","-forward","+moveright","-moveright","+jump","-jump","+attack;wait;-attack","-attack",
    "+attack","-attack","+reload","-reload","+attack","-attack","+reload","-reload",
    "weapon_knife","+attack","-attack","weapon_m4a1;+attack","-attack","ref_mark 0"
};
public plugin_init() {
    register_plugin("Local visual reference","2","CSCS");
    register_clcmd("ref_mark","mark");
    register_clcmd("ref_sequence","begin_sequence");
    register_clcmd("ref_gait","begin_gait");
    register_forward(FM_StartFrame,"sequence_frame");
    register_clcmd("ref_stock","refill_stock");
    register_clcmd("ref_cash","cash_fixture");
    register_clcmd("ref_outside","outside_fixture");
    register_forward(FM_PlayerPostThink, "frame_after_player", 1);
    set_task(0.1, "poll_commands", 0, "", 0, "b");
    trace_file = fopen("cscs-trace.csv","wt");
    if (trace_file) fprintf(trace_file,"run,t,world_t,buttons,x,y,z,vx,vy,vz,ground,eye,anim,weapon,clip,reserve,punch,team,cash,buyzone,hp,armor,model,fov^n");
    register_clcmd("ref_state","report_pose");
    register_clcmd("ref_account","account");
    register_clcmd("ref_site","site");
    register_clcmd("ref_warp","warp_fixture");
    register_clcmd("ref_object","object_state");
    register_clcmd("ref_loot","loot_fixture");
    register_event("SetFOV","fov_event","b");
    register_clcmd("ref_defuse_fixture","defuse_fixture");
    register_clcmd("ref_contact","contact_fixture");
    register_clcmd("ref_remove_one","one_infected_fixture");
    register_forward(FM_CmdStart,"fixture_input");
    register_clcmd("ref_eliminate","eliminate_fixture");
    register_event("BarTime","progress_event","b");
    register_event("TextMsg","text_event","a");
    register_event("SendAudio","audio_event","a");
    register_event("DeathMsg","death_event","a");
    register_event("TeamScore","score_event","a");
    register_clcmd("ref_rifle","rifle");
    register_clcmd("ref_pose","pose");
}
public rifle(id) {
    if (is_user_alive(id)) {
        if (!user_has_weapon(id,CSW_M4A1)) give_item(id, "weapon_m4a1");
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

public refill_stock(id) {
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

public cash_fixture(id) {
    new amount[12]; read_argv(1,amount,charsmax(amount));
    cs_set_user_money(id,clamp(str_to_num(amount),0,16000));
}
public outside_fixture(id) {
    new Float:pos[3] = {0.0,0.0,-200.0};
    engfunc(EngFunc_SetOrigin, id, pos);
}

public begin_gait(id) {
    begin_sequence(id);
    gait_only = 1;
}
public begin_sequence(id) {
    gait_only = 0;
    mark(id);
    sequence_step = 0;
    clock_report = 0.0;
}
public sequence_frame() {
    if (sequence_step < 0) return;
    new Float:elapsed = get_gametime() - start_time;
    if (elapsed >= clock_report) {
        new file = fopen("cscs-clock.txt", "wt");
        if (file) {
            fprintf(file,"%d,%.4f", sample_run, elapsed);
            fclose(file);
        }
        clock_report = elapsed + 0.025;
    }
    if (gait_only) {
        while(sequence_step<sizeof gait_time && elapsed>=gait_time[sequence_step]) {
            client_cmd(1,"%s",gait_input[sequence_step]);
            sequence_step++;
        }
        if(sequence_step==sizeof gait_time) sequence_step=-1;
        return;
    }
    while (sequence_step < sizeof sequence_time && elapsed >= sequence_time[sequence_step]) {
        client_cmd(1,"%s",sequence_input[sequence_step]);
        sequence_step++;
    }
    if (sequence_step == sizeof sequence_time) sequence_step = -1;
}

public account(id) {
    new label[48]; read_argv(1,label,charsmax(label));
    new file = fopen("cscs-account.csv","at");
    if (!file) return;
    for (new player=1; player<=get_maxplayers();player++) {
        if (!is_user_connected(player)) continue;
        new model[48],vm[96],Float:pos[3],clip,reserve;
        cs_get_user_model(player,model,charsmax(model));
        pev(player,pev_viewmodel2,vm,charsmax(vm)); pev(player,pev_origin,pos);
        new weapon=get_user_weapon(player,clip,reserve);
        fprintf(file,"%s,%.3f,%d,%d,%d,%d,%d,%s,%d,%d,%d,%d,%d,%d,%d,%s,%.1f,%.1f,%.1f^n",label,get_gametime(),player,
            is_user_bot(player),is_user_alive(player),_:cs_get_user_team(player),cs_get_user_money(player),model,
            nst_get_user_hand(player),cs_get_user_buyzone(player),weapon,clip,reserve,cs_get_user_zoom(player),get_user_health(player),vm,pos[0],pos[1],pos[2]);
    }
    fclose(file);
}
public site(id) {
    new site_arg[8]; read_argv(1,site_arg,charsmax(site_arg));
    new Float:pos[3]={1562.0,1438.0,-259.0};
    if (site_arg[0]=='b') {pos[0]=-1250.0; pos[1]=1700.0; pos[2]=-345.0;}
    if (site_arg[0]=='t') {pos[0]=-83.0; pos[1]=-1818.0; pos[2]=-220.0;}
    engfunc(EngFunc_SetOrigin,id,pos);
}
public text_event() {
    new msg[96];read_data(2,msg,charsmax(msg));
    log_to_file("cscs-events.log","%.3f TextMsg %s",get_gametime(),msg);
}
public audio_event() {
    new msg[96]; read_data(2,msg,charsmax(msg));
    log_to_file("cscs-events.log","%.3f SendAudio %s",get_gametime(),msg);
}
public score_event() {
    new team[24];read_data(1,team,charsmax(team));
    log_to_file("cscs-events.log","%.3f TeamScore %s %d", get_gametime(),team,read_data(2));
}
public death_event() {
    new weapon[32];read_data(4,weapon,charsmax(weapon));
    log_to_file("cscs-events.log","%.3f DeathMsg %d %d %s",get_gametime(),read_data(1),read_data(2),weapon);
}

public progress_event(id) {
    log_to_file("cscs-events.log","%.3f Progress %d %d",get_gametime(),id,read_data(1));
}
public object_state(id) {
    new label[40],file=fopen("cscs-object.csv","at");
    if (!file) return;
    read_argv(1,label,charsmax(label));
    for (new i=1;i<=get_maxplayers();i++) {
        if (!is_user_connected(i)) continue;
        fprintf(file,"%s,%.3f,%d,%d,%d,%d,%d,%d^n", label,get_gametime(),i,_:cs_get_user_team(i),is_user_alive(i),
            user_has_weapon(i,CSW_C4),pev(i,pev_flags) & FL_ONGROUND,cs_get_user_defuse(i));
    }
    new ent = engfunc(EngFunc_FindEntityByString,-1,"classname","grenade");
    while (pev_valid(ent)) {
        new Float:p[3],model[80];pev(ent,pev_origin,p);pev(ent,pev_model,model,charsmax(model));
        fprintf(file,"%s,%.3f,entity,%s,%.1f,%.1f,%.1f^n", label,get_gametime(),model,p[0],p[1],p[2]);
        ent=engfunc(EngFunc_FindEntityByString,ent,"classname","grenade");
    }
    fclose(file);
}
public eliminate_fixture(id) {
    new team[4];read_argv(1,team,charsmax(team));
    for (new actor=1;actor<=get_maxplayers();actor++) {
        if (is_user_alive(actor) && _:cs_get_user_team(actor)==str_to_num(team)) user_kill(actor);
    }
}

// Place a pair in the map's wide CT spawn for a controlled in-game melee input.
public contact_fixture(id) {
    forced_attack=0; forced_victim=0;
    new model[48];
    for (new i=1;i<=get_maxplayers();i++) {
        if (!is_user_alive(i)) continue;
        cs_get_user_model(i,model,charsmax(model));
        if (containi(model,"zombi")>=0 && !forced_attack) forced_attack=i;
        if (_:cs_get_user_team(i)==2 && !forced_victim) forced_victim=i;
    }
    if (!forced_attack || !forced_victim) return;
    new Float:p[3]={624.0,1488.0,-470.0},Float:angles[3]={0.0,0.0,0.0};
    engfunc(EngFunc_SetOrigin,forced_attack,p);
    set_pev(forced_attack,pev_v_angle,angles);
    set_pev(forced_attack,pev_angles,angles);
    set_pev(forced_attack,pev_fixangle,1);
    p[0]+=37.0;
    engfunc(EngFunc_SetOrigin,forced_victim,p);
    fixture_until=get_gametime()+1.2;
}
public fixture_input(id,handle,seed) {
    if (fixture_until < get_gametime() || !forced_attack || !forced_victim) return;
    if (id==forced_victim) {
        set_uc(handle,UC_Buttons,0);
        set_uc(handle,UC_ForwardMove,0.0);
        set_uc(handle,UC_SideMove,0.0);
    }
    if (id==forced_attack) {
        new Float:aim[3]={0.0,0.0,0.0};
        set_uc(handle,UC_ViewAngles,aim);
        set_uc(handle,UC_Buttons,IN_ATTACK);
        set_uc(handle,UC_ForwardMove,0.0);
        set_uc(handle,UC_SideMove,0.0);
    }
}
public one_infected_fixture(id) {
    new model[48];
    for(new i=1;i<=get_maxplayers();i++) {
        if (!is_user_alive(i)) continue;
        cs_get_user_model(i,model,charsmax(model));
        if(containi(model,"zombi")>=0) {user_kill(i);return;}
    }
}


// Switch the stationary fixture actor to the defending team after a valid plant.
// All progress, interruption, timer and score handling stays inside the original DLL.
public defuse_fixture(id) {
    new arg[8]; read_argv(1,arg,charsmax(arg));
    if (arg[0]=='t') {
        cs_set_user_team(id,CS_TEAM_T);
        return;
    }
    cs_set_user_team(id,CS_TEAM_CT);
    cs_set_user_defuse(id,arg[0]=='1');
    new Float:view[3]={80.0,0.0,0.0}, Float:point[3];
    pev(id,pev_origin,point);
    point[0]-=22.0;
    engfunc(EngFunc_SetOrigin,id,point);
    set_pev(id,pev_v_angle,view);set_pev(id,pev_angles,view);set_pev(id,pev_fixangle,1);
}

public warp_fixture(id) {
    new arg[24],Float:p[3],Float:angle[3],Float:zero[3];
    for(new i=0;i<3;i++) {read_argv(i+1,arg,charsmax(arg));p[i]=str_to_float(arg);}
    read_argv(4,arg,charsmax(arg));angle[1]=str_to_float(arg);
    engfunc(EngFunc_SetOrigin,id,p);set_pev(id,pev_velocity,zero);
    set_pev(id,pev_v_angle,angle);set_pev(id,pev_angles,angle);set_pev(id,pev_fixangle,1);
}

public fov_event(id) {
    if (id==1) log_to_file("cscs-events.log","%.3f SetFOV %d",get_gametime(),read_data(1));
}
public loot_fixture(id) {
    new prefix[16];read_argv(1,prefix,charsmax(prefix));
    new ent=engfunc(EngFunc_FindEntityByString,-1,"classname","weaponbox");
    while (pev_valid(ent)) {
        new model[96],Float:p[3];
        pev(ent,pev_model,model,charsmax(model));pev(ent,pev_origin,p);
        log_to_file("cscs-events.log","%.3f WeaponBox %s %.1f %.1f %.1f",get_gametime(),model,p[0],p[1],p[2]);
        if(containi(model,prefix)>=0) {
            p[2]+=20.0;
            engfunc(EngFunc_SetOrigin,id,p);
            return;
        }
        ent=engfunc(EngFunc_FindEntityByString,ent,"classname","weaponbox");
    }
}
