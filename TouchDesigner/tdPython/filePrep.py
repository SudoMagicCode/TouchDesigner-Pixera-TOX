import json
from datetime import datetime

import SudoMagic

OP_SOURCES: list[str] = ['base_workspace']
EXCLUDE_LIST: list[str] = ['base_template', 'base_icon']
EXPORT_TAGS = ['export']


class ToxExporter:
    def __init__(self, ownerOp: baseCOMP) -> None:
        self.ownerOp = ownerOp
        self.inventory = SudoMagic.entities.githubCollection()
        self.Release_dir_root: str = "../artifacts/"
        self.Log_file: str = "log.txt"
        self.save_buffer: COMP = ownerOp.op('base_save_buffer')
        self.template_tox: COMP = ownerOp.op('base_template')
        self.Create_pop_dialog: OP = ownerOp.op('iparSettings/popDialog')

        print("TOX Exporter Init")

    def Build_inventory(self) -> None:
        print(self.inventory.source)
        self._build_inventory()

    def Build_for_release(self) -> None:
        self._write_action_to_log("Starting Build process in TD")
        # build inventory
        self._build_inventory(log_to_file=True)

        # exit project
        project.quit(force=True)

    def _create_new_tox_cb(self, info):
        button_index = info.get('buttonNum')

        match button_index:
            case 1:

                current_pane: Pane = ui.panes.current
                new_tox = self.save_buffer.copy(self.template_tox)
                user_text = info.get('enteredText')
                new_tox.par.Compname = user_text
                new_tox.name = f'base_{tdu.validName(user_text.lower())}'
                new_tox.par.Tdversion = app.version
                new_tox.par.Tdbuild = app.build
                new_tox.par.Lastsaved = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                current_pane.placeOPs([new_tox])
            case _:
                pass

    def Create_new_tox(self) -> None:
        self.Create_pop_dialog.Open(callback=self._create_new_tox_cb)

    def Handle_shortcut(self, shortcut: str) -> None:
        match shortcut:
            case 'ctrl.shift.n':
                self.Create_new_tox()
            case _:
                pass

    def _build_inventory(self, log_to_file: bool = False) -> None:
        self.inventory.author = ipar.Settings.Author.eval()
        self.inventory.source = 'local_files'

        print('-> Starting build process')

        for each_source in OP_SOURCES:
            pixera_toxes: list = op.PROJECT.op(
                each_source).findChildren(type=baseCOMP, depth=1, tags=EXPORT_TAGS)

            # handle each example itself
            for each_tox in pixera_toxes:
                # skip template and icon ops
                if each_tox.name in EXCLUDE_LIST:
                    pass
                else:

                    print(f'---> saving {each_tox.name}')
                    self._write_action_to_log(
                        f'processing | {each_tox.name}')
                    info: dict = self._generate_op_info(
                        each_tox, each_tox.name)
                    self.inventory.collection.append(info)

        print('-> completing build')
        self.write_inventory_to_file(self.inventory.to_dict())

    def _generate_op_info(self, target_op, path: str) -> dict:
        type_tag: SudoMagic.entities.cloudPaletteTypes.notYetAssigned

        # assign type tag
        if 'block' in target_op.tags:
            type_tag = SudoMagic.entities.cloudPaletteTypes.folder
        else:
            try:
                type_tag_as_string: str = target_op.par.Remotetype.eval()
                if type_tag_as_string == 'tdComp':
                    type_tag = SudoMagic.entities.cloudPaletteTypes.tdComp
                else:
                    type_tag = SudoMagic.entities.cloudPaletteTypes.tdTemplate
            except Exception as e:
                print(e)

        remote_op: SudoMagic.entities.remoteTox = SudoMagic.entities.remoteTox()
        # generate all the info needed for dict
        remote_op.asset_path
        remote_op.path = path
        remote_op.type_tag = type_tag
        remote_op.display_name = target_op.par.Blockname.eval(
        ) if 'block' in target_op.tags else target_op.par.Compname.eval()
        remote_op.tox_version = '' if 'block' in target_op.tags else target_op.par.Toxversion.eval()
        remote_op.last_updated = '' if 'block' in target_op.tags else target_op.par.Lastsaved.eval()
        remote_op.td_version = '' if 'block' in target_op.tags else f'{target_op.par.Tdversion.eval()}.{target_op.par.Tdbuild.eval()}'
        remote_op.opFamilies = []
        remote_op.opTypes = []

        # write op to disk and generate path
        if 'block' in target_op.tags:
            remote_op.summary = target_op.par.Summarycontents.eval().text
        else:
            children_ops = target_op.findChildren()
            remote_op.asset_path = self.save_external(target_op)
            remote_op.opFamilies = list(
                set([each_op.family for each_op in children_ops]))
            remote_op.opTypes = list(
                set([each_op.OPType for each_op in children_ops]))

        return remote_op.to_dict()

    def _write_action_to_log(self, message: str) -> None:
        with open(self.Log_file, 'a+') as logFile:
            logFile.write(f"{message}\n")

    def write_inventory_to_file(self, inventory: dict) -> None:

        print('--> writing inventory to file')
        with open(f'{self.Release_dir_root}inventory.json', 'w+') as file:
            file.write(json.dumps(inventory))

    def save_external(self, target_op) -> str:
        asset_path = f'{target_op.name}.tox'
        save_path = f'{self.Release_dir_root}{asset_path}'

        copy: COMP = self.save_buffer.copy(target_op)
        copy.color = (0.67, 0.67, 0.67)
        copy.store("author", ipar.Settings.Author.eval())
        copy.save(save_path)
        copy.destroy()

        return asset_path
