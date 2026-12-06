import { LightningElement, api } from 'lwc';
import { loadStyle } from 'lightning/platformResourceLoader';
import getCases from '@salesforce/apex/Bento_Ctrl.getCases';
import OPENMOJI from '@salesforce/resourceUrl/bentoOpenmoji';
import FONTS from '@salesforce/resourceUrl/bentoFonts';
import TITLE from '@salesforce/label/c.Bento_Title';
import INTRO from '@salesforce/label/c.Bento_Intro';
import CREATE from '@salesforce/label/c.Bento_Create';
import EMPTY from '@salesforce/label/c.Bento_Empty';
import LOADING from '@salesforce/label/c.Bento_Loading';
import ERROR from '@salesforce/label/c.Bento_Error';
import CREDITS from '@salesforce/label/c.Bento_Credits';
import CLOSE from '@salesforce/label/c.Bento_Close';
import LINKEDIN from '@salesforce/label/c.Bento_LinkedIn';

const COLORS = ['paper', 'buoy', 'lamp', 'ink', 'sky'];
// Skeleton tiles keep the wall full while there are few cases: 12 cells at least, 2 free slots at least
const MIN_CELLS = 12;
const MIN_FREE_SLOTS = 2;
const LINKEDIN_PREFIX = 'https://www.linkedin.com/in/';

/**
 * Public bento: one tile per BentoCase__mdt record. Color and pattern are derived from the case key.
 * A tap on a tile opens the whole case (small tiles cannot show the comment).
 */
export default class BentoWall extends LightningElement {
    @api labUrl;
    labels = { TITLE, INTRO, CREATE, EMPTY, LOADING, ERROR, CREDITS, CLOSE, LINKEDIN };
    cases;
    selected;
    hasError = false;

    connectedCallback() {
        // Self-hosted fonts (no third-party domain); system fonts remain the fallback
        loadStyle(this, `${FONTS}/fonts.css`).catch(() => {});
        getCases()
            .then((records) => {
                this.cases = records.map((record) => this.decorate(record));
            })
            .catch(() => {
                this.hasError = true;
            });
    }

    decorate(record) {
        let hash = 0;
        for (const char of record.key) {
            hash = (hash * 31 + char.charCodeAt(0)) >>> 0;
        }
        const color = COLORS[hash % COLORS.length];
        // One tile out of five gets a striped background
        const pattern = (hash >>> 8) % 5 === 0 ? ' striped' : '';
        return {
            ...record,
            logoUrl: `${OPENMOJI}/${encodeURIComponent(record.logo)}.svg`,
            // Records can also be edited by hand: only LinkedIn profiles are turned into links
            profileUrl: record.linkedInUrl && record.linkedInUrl.startsWith(LINKEDIN_PREFIX) ? record.linkedInUrl : null,
            hasAuthor: !!(record.photo || record.authorName),
            className: `tile w${record.width} h${record.height} ${color}${pattern}`,
            detailClass: `detail ${color}`
        };
    }

    // Skeleton tiles: where the next cases will go, each one a link to the Lab form
    get freeSlots() {
        if (!this.cases) {
            return [];
        }
        const used = this.cases.reduce((sum, item) => sum + item.width * item.height, 0);
        const count = Math.max(MIN_FREE_SLOTS, MIN_CELLS - used);
        return Array.from({ length: count }, (_, index) => ({ key: `free-${index}` }));
    }

    get isLoading() {
        return !this.cases && !this.hasError;
    }

    get isEmpty() {
        return !!this.cases && this.cases.length === 0;
    }

    handleOpen(event) {
        const { key } = event.currentTarget.dataset;
        this.selected = this.cases.find((item) => item.key === key);
    }

    handleClose() {
        this.selected = null;
    }

    handleKeydown(event) {
        if (event.key === 'Escape') {
            this.handleClose();
        }
    }

    renderedCallback() {
        if (this.selected) {
            this.template.querySelector('.close')?.focus();
        }
    }
}
